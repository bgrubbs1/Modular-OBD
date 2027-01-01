"""Serve one board's public module metadata and, where enabled, summarize pasted CAN logs.

Usage: python tools/module_mcp.py --module "C:/path/to/plugin/module.json"
"""

import argparse
import json
import math
import re
import sys
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path
from urllib.parse import unquote, urlsplit


PROTOCOL_VERSIONS = ("2025-11-25", "2025-06-18")
SERVER_VERSION = "1.0.0"
MAX_MODULE_BYTES = 256 * 1024
MAX_MESSAGE_BYTES = 1024 * 1024
MAX_LOG_CHARS = 65_536
MAX_LOG_LINES = 1024
NANOSECONDS_PER_SECOND = 1_000_000_000
MODULE_TEXT_FIELDS = ("id", "title", "revision", "kind", "status", "purpose")
MODULE_LIST_FIELDS = ("capabilities", "limitations")

# Compact can-utils log format, as emitted by candump -L and candump -l.
LOG_LINE = re.compile(
    r"\((?P<seconds>[0-9]{1,20})\.(?P<fraction>[0-9]{1,9})\)[ \t]+"
    r"(?P<channel>[A-Za-z0-9_.@-]{1,32})[ \t]+"
    r"(?P<identifier>[0-9A-Fa-f]{3}|[0-9A-Fa-f]{8})#(?P<body>[!-~]*)"
)
HEX_DIGITS = "0123456789ABCDEFabcdef"
PAYLOAD = re.compile(r"(?:[0-9A-Fa-f]{2}(?:\.?[0-9A-Fa-f]{2})*)?")
REMOTE = re.compile(r"[Rr](?P<requested>[0-8])?")


class RpcError(Exception):
    def __init__(self, code: int, message: str):
        super().__init__(message)
        self.code = code


@dataclass(frozen=True)
class Frame:
    channel: str
    frame_type: str
    identifier: str
    id_width_bits: int | None
    payload_bytes: int
    requested_bytes: int | None = None
    raw_dlc: int | None = None
    fd_flags: int | None = None


def reject_non_json_number(token: str) -> None:
    raise ValueError(f"{token} is not a JSON number")


def parse_json_float(token: str) -> float:
    value = float(token)
    if not math.isfinite(value):
        raise ValueError("JSON number is outside the supported finite range")
    return value


def parse_json(contents: bytes, encoding: str = "utf-8") -> object:
    return json.loads(
        contents.decode(encoding),
        parse_constant=reject_non_json_number,
        parse_float=parse_json_float,
    )


def is_repo_relative(value: str) -> bool:
    url = urlsplit(value)
    path = unquote(url.path)
    return (
        not (url.scheme or url.netloc or value.startswith(("/", "\\")))
        and bool(path)
        and not path.startswith("/")
        and "\\" not in path
        and ":" not in path.split("/", 1)[0]
        and ".." not in path.split("/")
    )


def load_module(path: Path) -> dict:
    if not path.is_absolute() or not path.is_file():
        raise ValueError("--module must name an absolute metadata file path")
    with path.open("rb") as source:
        contents = source.read(MAX_MODULE_BYTES + 1)
    if len(contents) > MAX_MODULE_BYTES:
        raise ValueError(f"module JSON exceeds {MAX_MODULE_BYTES} bytes")

    module = parse_json(contents, encoding="utf-8-sig")
    if not isinstance(module, dict):
        raise ValueError("module JSON must be an object")
    for key in MODULE_TEXT_FIELDS:
        if not isinstance(module.get(key), str):
            raise ValueError(f"module {key} must be a string")
    for key in MODULE_LIST_FIELDS:
        values = module.get(key)
        if not isinstance(values, list) or not all(isinstance(value, str) for value in values):
            raise ValueError(f"module {key} must be an array of strings")

    ports = module.get("ports")
    if not isinstance(ports, list) or not all(
        isinstance(port, dict)
        and isinstance(port.get("name"), str)
        and isinstance(port.get("role"), str)
        and isinstance(port.get("pins"), dict)
        for port in ports
    ):
        raise ValueError("module ports must be an array of objects with name, role, and pins")
    artifacts = module.get("artifacts")
    if not isinstance(artifacts, dict) or not all(
        isinstance(value, str) and is_repo_relative(value) for value in artifacts.values()
    ):
        raise ValueError("module artifacts must map labels to repo-relative paths")
    keys = (*MODULE_TEXT_FIELDS, *MODULE_LIST_FIELDS, "ports", "artifacts")
    return {key: module[key] for key in keys}


def parse_frame(line: str) -> tuple[int, Frame]:
    match = LOG_LINE.fullmatch(line)
    if match is None:
        raise ValueError("expected compact candump format (seconds.fraction) channel ID#frame")
    seconds, fraction, channel, identifier, body = match.groups()
    timestamp_ns = int(seconds) * NANOSECONDS_PER_SECOND + int(fraction.ljust(9, "0"))
    identifier = identifier.upper()
    value = int(identifier, 16)
    is_error = len(identifier) == 8 and 0x20000000 <= value <= 0x3FFFFFFF
    id_width = 11 if len(identifier) == 3 else 29
    if not is_error and value >= 1 << id_width:
        raise ValueError("identifier exceeds the range of its logged width")

    if body.startswith("#"):
        if is_error or len(body) == 1 or body[1] not in HEX_DIGITS:
            raise ValueError("invalid CAN FD identifier or flags")
        flags = int(body[1], 16)
        payload = body[2:]
        if payload.startswith(".") and len(payload) > 1:
            payload = payload[1:]
        length = payload_length(payload, maximum=64)
        return timestamp_ns, Frame(channel, "fd_data", identifier, id_width, length, fd_flags=flags)

    payload, separator, raw_dlc = body.partition("_")
    if separator and (len(raw_dlc) != 1 or raw_dlc not in "9ABCDEFabcdef"):
        raise ValueError("invalid raw Classical CAN DLC")
    dlc = int(raw_dlc, 16) if separator else None
    remote = REMOTE.fullmatch(payload)
    if remote is not None:
        if is_error:
            raise ValueError("an error record cannot be a remote request")
        requested = int(remote["requested"] or "0")
        if dlc is not None and requested != 8:
            raise ValueError("a raw DLC above 8 requires a logged length of 8")
        return timestamp_ns, Frame(channel, "classic_rtr", identifier, id_width, 0, requested, dlc)

    length = payload_length(payload, maximum=8)
    if dlc is not None and (length != 8 or is_error):
        raise ValueError("a raw DLC above 8 requires a Classical CAN data frame of 8 bytes")
    frame_type = "error" if is_error else "classic_data"
    return timestamp_ns, Frame(
        channel, frame_type, identifier, None if is_error else id_width, length, raw_dlc=dlc
    )


def payload_length(payload: str, maximum: int) -> int:
    if len(payload) > maximum * 3 - 1 or PAYLOAD.fullmatch(payload) is None:
        raise ValueError(f"expected up to {maximum} complete hexadecimal payload bytes")
    length = (len(payload) - payload.count(".")) // 2
    if length > maximum:
        raise ValueError(f"payload exceeds {maximum} bytes")
    return length


def timestamp_text(nanoseconds: int) -> str:
    seconds, fraction = divmod(nanoseconds, NANOSECONDS_PER_SECOND)
    return f"{seconds}.{fraction:09d}"


def summarize_timing(timestamps: list[int]) -> dict:
    earliest, latest = min(timestamps), max(timestamps)
    steps = [later - earlier for earlier, later in zip(timestamps, timestamps[1:])]
    return {
        "first_timestamp": timestamp_text(timestamps[0]),
        "last_timestamp": timestamp_text(timestamps[-1]),
        "earliest_timestamp": timestamp_text(earliest),
        "latest_timestamp": timestamp_text(latest),
        "span_seconds": timestamp_text(latest - earliest),
        "equal_steps": steps.count(0),
        "backward_steps": sum(step < 0 for step in steps),
    }


def summarize_candump(text: str) -> dict:
    if len(text) > MAX_LOG_CHARS:
        raise ValueError(f"text exceeds {MAX_LOG_CHARS} characters")
    lines = text.removeprefix("\ufeff").splitlines()
    if len(lines) > MAX_LOG_LINES:
        raise ValueError(f"text exceeds {MAX_LOG_LINES} lines")

    timestamps = []
    timestamps_by_channel = {}
    counts = Counter()
    for line_number, line in enumerate(lines, start=1):
        line = line.strip(" \t")
        if not line:
            continue
        try:
            timestamp, frame = parse_frame(line)
        except ValueError as error:
            raise ValueError(f"Line {line_number}: {error}") from error
        timestamps.append(timestamp)
        timestamps_by_channel.setdefault(frame.channel, []).append(timestamp)
        counts[frame] += 1
    if not timestamps:
        raise ValueError("text contains no compact candump frames")

    return {
        "frame_count": len(timestamps),
        "timing": summarize_timing(timestamps),
        "channels": {
            channel: {"frame_count": len(times), "timing": summarize_timing(times)}
            for channel, times in timestamps_by_channel.items()
        },
        "frame_groups": [
            {**asdict(frame), "id_hex_digits": len(frame.identifier), "count": count}
            for frame, count in counts.items()
        ],
        "notes": [
            "Timing uses the timestamps in input row order. Clock basis is unspecified.",
            "Capture completeness and dropped-frame counts are unknown from these rows.",
        ],
    }


def tool_description(name: str, description: str, input_schema: dict) -> dict:
    return {
        "name": name,
        "description": description,
        "inputSchema": input_schema,
        "annotations": {"readOnlyHint": True, "openWorldHint": False},
    }


def tool_result(value: dict) -> dict:
    return {
        "content": [{"type": "text", "text": json.dumps(value, separators=(",", ":"))}],
        "structuredContent": value,
    }


def tool_input_error(message: str) -> dict:
    return {"content": [{"type": "text", "text": message}], "isError": True}


def rpc_error(request_id: str | int | None, code: int, message: str) -> dict:
    return {"jsonrpc": "2.0", "id": request_id, "error": {"code": code, "message": message}}


class ModuleServer:
    def __init__(self, module: dict):
        self.module = module
        self.state = "new"
        empty_schema = {"type": "object", "additionalProperties": False}
        self.tools = [
            tool_description("module_info", "Return the module's public metadata.", empty_schema),
            tool_description("module_ports", "Return the documented ports and pin roles.", empty_schema),
        ]
        if "can-capture" in module["capabilities"]:
            self.tools.append(
                tool_description(
                    "summarize_candump",
                    "Summarize pasted compact candump log rows by channel, frame shape, and order.",
                    {
                        "type": "object",
                        "properties": {
                            "text": {"type": "string", "minLength": 1, "maxLength": MAX_LOG_CHARS}
                        },
                        "required": ["text"],
                        "additionalProperties": False,
                    },
                )
            )

    def handle(self, request: object) -> dict | None:
        if not isinstance(request, dict):
            return rpc_error(None, -32600, "Invalid Request")
        request_id = request.get("id")
        has_id = "id" in request
        if has_id and type(request_id) not in (str, int):
            return rpc_error(None, -32600, "Invalid MCP request id")
        method = request.get("method")
        if request.get("jsonrpc") != "2.0" or not isinstance(method, str):
            return rpc_error(request_id, -32600, "Invalid Request")

        params = request.get("params", {})
        if not has_id:
            if (
                method == "notifications/initialized"
                and isinstance(params, dict)
                and self.state == "initializing"
            ):
                self.state = "ready"
            return None
        if not isinstance(params, dict):
            return rpc_error(request_id, -32602, "params must be an object")
        try:
            result = self.dispatch(method, params)
        except RpcError as error:
            return rpc_error(request_id, error.code, str(error))
        return {"jsonrpc": "2.0", "id": request_id, "result": result}

    def dispatch(self, method: str, params: dict) -> dict:
        if method == "ping":
            return {}
        if method == "initialize":
            return self.initialize(params)
        if method not in ("tools/list", "tools/call"):
            raise RpcError(-32601, "Method not found")
        if self.state != "ready":
            raise RpcError(-32002, "Server is awaiting MCP initialization")
        if method == "tools/list":
            if params.get("cursor") is not None:
                raise RpcError(-32602, "This tool list does not issue cursors")
            return {"tools": self.tools}
        return self.call_tool(params)

    def initialize(self, params: dict) -> dict:
        if self.state != "new":
            raise RpcError(-32600, "initialize may be sent once per connection")
        version = params.get("protocolVersion")
        client_info = params.get("clientInfo")
        if (
            not isinstance(version, str)
            or not isinstance(params.get("capabilities"), dict)
            or not isinstance(client_info, dict)
            or not all(isinstance(client_info.get(key), str) for key in ("name", "version"))
        ):
            raise RpcError(-32602, "initialize requires protocolVersion, capabilities, and clientInfo")
        self.state = "initializing"
        return {
            "protocolVersion": version if version in PROTOCOL_VERSIONS else PROTOCOL_VERSIONS[0],
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": {"name": f"module-{self.module['id']}", "version": SERVER_VERSION},
        }

    def call_tool(self, params: dict) -> dict:
        name = params.get("name")
        arguments = params.get("arguments", {})
        if not isinstance(name, str) or not isinstance(arguments, dict):
            raise RpcError(-32602, "tools/call requires a name and an arguments object")
        if name not in {tool["name"] for tool in self.tools}:
            raise RpcError(-32602, "Unknown tool")
        if name == "summarize_candump":
            if arguments.keys() != {"text"} or not isinstance(arguments["text"], str):
                return tool_input_error("Pass a single text argument containing compact candump rows.")
            try:
                return tool_result(summarize_candump(arguments["text"]))
            except ValueError as error:
                return tool_input_error(str(error))
        if arguments:
            return tool_input_error(f"{name} takes no arguments.")
        if name == "module_info":
            return tool_result(self.module)
        return tool_result({key: self.module[key] for key in ("id", "revision", "ports")})


def serve(server: ModuleServer) -> None:
    input_stream = sys.stdin.buffer
    output_stream = sys.stdout.buffer
    while line := input_stream.readline(MAX_MESSAGE_BYTES + 1):
        if len(line) > MAX_MESSAGE_BYTES:
            while line and not line.endswith(b"\n"):
                line = input_stream.readline(MAX_MESSAGE_BYTES + 1)
            response = rpc_error(None, -32600, f"Request exceeds {MAX_MESSAGE_BYTES} bytes")
        else:
            try:
                request = parse_json(line)
            except (ValueError, RecursionError):
                response = rpc_error(None, -32700, "Parse error")
            else:
                response = server.handle(request)
        if response is not None:
            output_stream.write(json.dumps(response, separators=(",", ":")).encode("utf-8") + b"\n")
            output_stream.flush()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    bundled_module = Path(__file__).resolve().parent.parent / "module.json"
    parser.add_argument("--module", type=Path, default=bundled_module, help="absolute module metadata JSON path")
    args = parser.parse_args()
    try:
        module = load_module(args.module)
    except (OSError, ValueError, RecursionError) as error:
        print(f"module_mcp: {error}", file=sys.stderr)
        return 2
    try:
        serve(ModuleServer(module))
    except BrokenPipeError:
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

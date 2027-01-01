"""Build R06A receive-only firmware against a pinned Nuvoton BSP."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

BSP_COMMIT = "17e0321b3566718f6ac993c8a16510045272e8b5"
HERE = Path(__file__).resolve().parent
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def run(args, capture=False):
    result = subprocess.run(
        [str(arg) for arg in args], text=True,
        capture_output=True, creationflags=NO_WINDOW, timeout=60,
    )
    if result.returncode:
        raise SystemExit(result.stderr.strip() or result.stdout.strip()
                         or f"{args[0]} exited with status {result.returncode}")
    if result.stderr:
        print(result.stderr.rstrip(), flush=True)
    return result.stdout if capture else None


def usb_id(text):
    try:
        vid, pid = (int(word, 16) for word in text.split(":"))
    except ValueError as exc:
        raise argparse.ArgumentTypeError("Use hexadecimal VID:PID") from exc
    if not (0 < vid < 65535 and 0 < pid < 65535):
        raise argparse.ArgumentTypeError("VID and PID must be in 0001–fffe")
    return vid, pid


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build(sdk, toolchain, output, usb, channels):
    lib = sdk / "Library"
    m460 = lib / "Device/Nuvoton/m460"
    drivers = lib / "StdDriver"
    gcc = toolchain / ("arm-none-eabi-gcc.exe" if os.name == "nt" else "arm-none-eabi-gcc")
    objcopy = gcc.with_name(gcc.name.replace("gcc", "objcopy"))
    size = gcc.with_name(gcc.name.replace("gcc", "size"))
    nm = gcc.with_name(gcc.name.replace("gcc", "nm"))
    image = output / f"m0-r06-listen-{channels}ch"
    image.parent.mkdir(parents=True, exist_ok=True)
    linker = output / "m463sgcae.ld"
    template = (m460 / "Source/GCC/gcc_arm_128k.ld").read_text()
    adjusted, changes = re.subn(
        r"(\bFLASH\s*\([^)]*\)\s*:\s*ORIGIN\s*=\s*[^,]+,\s*LENGTH\s*=\s*)0x80000\b",
        r"\g<1>0x40000", template,
    )
    if changes != 1:
        raise SystemExit("Unexpected BSP flash memory declaration")
    linker.write_text(adjusted.replace("/* 512k */", "/* 256k */"), encoding="ascii")
    flags = [
        "-mcpu=cortex-m4", "-mthumb", "-mfloat-abi=soft", "-Os", "-g",
        "-ffunction-sections", "-fdata-sections", "-std=gnu11",
        f"-DM0_CHANNELS={channels}", f"-DM0_USB_VID={usb[0]}",
        f"-DM0_USB_PID={usb[1]}",
        "-I", m460 / "Include", "-I", lib / "CMSIS/Include",
        "-I", drivers / "inc", "-I", HERE / "src",
    ]
    own = [HERE / "src" / name for name in ("main.c", "gs_usb.c", "board.c", "usb.c")]
    if channels == 4:
        own.append(HERE / "src/mcp2518.c")
    vendor = [
        m460 / "Source/GCC/startup_m460.S", m460 / "Source/system_m460.c",
        *(drivers / "src" / f"{name}.c" for name in ("clk", "sys", "gpio", "canfd", "spi", "hsusbd")),
    ]
    objects = []
    for source in own + vendor:
        obj = output / f"{source.stem}-{channels}.o"
        warnings = ["-Wall", "-Wextra", "-Werror"] if source in own else []
        run([gcc, *flags, *warnings, "-c", source, "-o", obj])
        objects.append(obj)
    elf = image.with_suffix(".elf")
    binary = image.with_suffix(".bin")
    run([
        gcc, *flags[:3], "--specs=nosys.specs", "-T", linker,
        f"-Wl,--gc-sections,-Map,{image.with_suffix('.map')}",
        *objects, "-o", elf,
    ])
    run([objcopy, "-O", "binary", elf, binary])
    run([objcopy, "-O", "ihex", elf, image.with_suffix(".hex")])
    symbol_table = run([nm, elf], capture=True)
    if any(token in symbol_table for token in ("CANFD_Transmit", "CANFD_PushTx")):
        raise SystemExit("Receive-only image contains a CAN transmit routine")
    sections = run([size, elf], capture=True).strip()
    print(sections, flush=True)
    return {
        "channels": channels, "board": "R06A" if channels == 2 else "R06A + CAN34-R02",
        "binary": binary.name, "bytes": binary.stat().st_size, "sha256": sha256(binary),
        "sections": sections, "hardware_tested": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdk", type=Path, required=True, help="local Nuvoton M460BSP checkout")
    parser.add_argument("--toolchain", type=Path, required=True, help="Arm GNU toolchain bin directory")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--channels", type=int, choices=(2, 4), nargs="+", default=(2, 4))
    ids = parser.add_mutually_exclusive_group(required=True)
    ids.add_argument("--usb-id", type=usb_id, help="your assigned USB VID:PID")
    ids.add_argument("--bench-id", action="store_true", help="reuse legacy lab VID:PID 1d50:606f")
    args = parser.parse_args()
    sdk = args.sdk.resolve()
    if run(["git", "-C", sdk, "rev-parse", "HEAD"], capture=True).strip() != BSP_COMMIT:
        parser.error(f"Use Nuvoton M460BSP commit {BSP_COMMIT}")
    if run(["git", "-C", sdk, "status", "--porcelain", "--", "Library"], capture=True).strip():
        parser.error("The BSP Library must match its pinned revision")
    usb = (0x1D50, 0x606F) if args.bench_id else args.usb_id
    output = args.output.resolve()
    records = [build(sdk, args.toolchain.resolve(), output, usb, ch) for ch in dict.fromkeys(args.channels)]
    manifest = {"bsp_commit": BSP_COMMIT, "vid_pid": "%04x:%04x" % usb, "bench_id": args.bench_id, "images": records}
    (output / "firmware-build.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="ascii")
    print(output / "firmware-build.json")


if __name__ == "__main__":
    main()

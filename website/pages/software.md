# USB capture software

Use the Windows bridge to capture Classical CAN and CAN FD from the M0. It can record candump logs directly or send the selected channels to CANExplorer over local Socketcand.

[Download Windows ZIP · {{SOFTWARE_TAG}}]({{SOFTWARE_DOWNLOAD}}){ .md-button .md-button--primary }
[All releases](https://github.com/bgrubbs1/Modular-OBD-Software/releases){ .md-button }

## Set up capture

1. Extract the Windows ZIP and run `Install.cmd` with Python 3.10 or later available.
2. Connect the populated M0 using a data-capable USB-C cable and the matching receive firmware.
3. Use `Capture-CAN1.cmd`, `Capture-2.cmd`, or `Capture-4.cmd` for the selected profile. Four channels require the powered CAN34 expansion.
4. Open CANExplorer with a local Socketcand connection or use `--log` to save a capture for later analysis. Run `Analyze-Log.cmd` to export CSV. Optional DBC decoding requires Python 3.11 or later and the decoder dependencies.

Windows setup and one-, two-, and four-channel synthetic capture passed. Physical USB enumeration and sustained capture still need bench verification. [Windows installation guide](https://github.com/bgrubbs1/Modular-OBD-Software/blob/main/install/windows/README.md) · [Firmware source]({{SOURCE_URL}}/tree/{{REVISION}}/firmware/m0-r06) · [CANExplorer downloads](https://github.com/AKJ7/CANExplorer/releases) · [Source credits](https://github.com/bgrubbs1/Modular-OBD-Software/blob/main/CREDITS.md)

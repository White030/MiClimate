# Xiaomi Temperature and Humidity Monitor 3 Mini on your desktop

Unofficial Rainmeter skin for Windows 11 · 1.1.0 · [中文](README.md)

![Rainmeter running with simulated readings](preview.png)

See temperature, relative humidity and the most recent update on your desktop. The screenshot shows synthetic readings in an isolated Rainmeter instance. The listener receives local BLE advertisements. No gateway, firmware changes or ongoing cloud access are needed.

## Set up

[Download for Windows x64](https://github.com/White030/MiClimate/releases/download/v1.1.0/MiClimate-1.1.0-Windows-x64.zip) · [SHA-256](https://github.com/White030/MiClimate/releases/download/v1.1.0/SHA256SUMS.txt)

1. Check the label. This version targets one stock **MJWSD06MMC** with product ID 0x55B5. Use only devices you are authorized to access. A Windows BLE adapter is required.
2. Install [Rainmeter 4.5](https://www.rainmeter.net/) in standard mode and run it once. Install [64-bit Python 3.12](https://www.python.org/downloads/windows/) with Launcher, pip and Tk.
3. Extract the entire ZIP and double-click **Install.cmd** as a standard user. It downloads pinned wheels from PyPI, checks hashes, runs offline tests and creates a new MiClimate folder under Skins. Use a local, private skins directory. An existing folder stops installation.
4. Pair the monitor in Xiaomi Home. Briefly press its button as directed in the manual to enable broadcasting. A long press can reset it. Leave the device details screen and keep only one matching monitor nearby.
5. In the installed folder run **Bind-Local.cmd** with your own 32-character hex bind key, or **Bind-QR.cmd** for mainland China accounts. Scan the QR code in Xiaomi Home and confirm authorization. The latter requests homes, devices and the matching key from Xiaomi. Existing valid bindings can be reused.
6. Refresh all in Rainmeter and load MiClimate / MiClimate.ini. Binding dialogs and the panel are in Chinese. Allow several minutes for both values.

## Troubleshooting and removal

A dash means a reading is missing or over 24 hours old. The timestamp reflects the newer reading. Check Bluetooth, region, model and range. Close phone device details and refresh the skin. Re-enroll after resetting the device or changing PC or Windows account. Never bypass hash failures.

Unload the skin to stop listening within about one minute. Move the installed folder out of Skins after shutdown. Keep a backup of the old skin, source and private data before upgrading. Restore at the original path to roll back. No new startup task is created. See [security notes](SECURITY.md) and [third-party notices](THIRD_PARTY.md).

1.1.0 adds installation, pinned downloads, binding launchers and network restrictions to 1.0.4. Verified isolated installation, overwrite refusal, offline tests, simulated sign-in and synthetic Rainmeter display. A Windows BLE receiver detected a matching encrypted advertisement. QR enrollment and both readings were verified on one device. Updates may arrive several minutes apart. Provided as is for personal reference. No measurement or availability guarantees.

## Copyright and license

Copyright (c) 2027 White030

Original code and documentation are available under the [MIT License](LICENSE). Include the copyright and permission notices in all copies or substantial portions of the software. [Third-party components](THIRD_PARTY.md) retain their respective licenses.

# Public open-source and research feature clues

This document records what third-party reverse engineering publicly exposed, and what this repository actually implemented.

## Implemented in this repository

- Offline PC Connect first-sync compatibility flow.
- Local dummy profile/device/goal/event/config responses.
- Local TLS + hosts interception for retired Nike domains.
- Read-only USB HID probe for state, RTC, name, serial, protocol version, battery and desktop statistics.

## Public upstream command clues (not implemented here)

Evilsocket's BLE reverse engineering published the following command categories:

- `Cmd_Settings_Get`: read a setting by code.
- `Cmd_Settings_Get_Activity_Stats`: read activity statistics.
- `Cmd_Settings_Get_Boolean`, `Cmd_Settings_Get_Int`, `Cmd_Settings_Get_MoveReminder`: read typed settings.
- `Cmd_Settings_Set`: write a setting by code.
- `Cmd_Settings_Set_MoveReminder`: configure the move reminder.
- `Cmd_UploadGraphic`: upload a bitmap to show on the LED screen; described as a subclass of a generic memory block command.
- `Cmd_UploadGraphicsPack`: purpose not fully documented publicly.
- `Cmd_Version`: read firmware version.
- Direct device memory read/write, reportedly up to 65 KB.
- Non-production commands such as bootloader mode and device self-test.

These are BLE GATT protocol clues. The tested band did not advertise BLE after USB setup, so this repository did not implement or verify them over BLE.

## Firmware-level research

A 2016 security study on wearable trackers reports that the early Nike+ FuelBand uses an STM32L-series MCU without firmware signature or read/write protection in the device analyzed, and that DFU mode could be entered by changing a MCU pin logic level. The same paper describes extracting original firmware and installing a modified firmware image that could change displayed text.

This is a hardware/DFU route, not a USB HID setting command. It was not attempted in this repair because it carries bricking and permanent modification risk.

## Other practical limits

- No mature open-source offline mobile control端 was found in public search. The main reusable open-source BLE artifact is evilsocket's Android PoC source; it has no prebuilt release APK.
- Cloud history, friends, leaderboards, achievements and official mobile sync cannot be restored by a local dummy server alone, because those features relied on Nike backend state and account services that were retired.

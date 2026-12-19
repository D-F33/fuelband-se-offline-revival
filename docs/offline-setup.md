# Offline setup record (2026-12-19)

## Device and software

- USB: `VID 0x11AC / PID 0x317D`
- Serial: redacted in public notes as `70MA2C9P****05`
- Firmware: `A0.46.2296a`; protocol version 6
- Bluetooth address: redacted in public notes as `9C:A1:34:**:**:1C`
- Windows Nike+ Connect: `6.6.34.131` on Windows 11 22631
- Final device driver: HidUsb. The older libwdi/WinUSB binding was backed up locally but is not published.

## Blockers solved during testing

1. **TLS handshake failed (`result = 35`, SSL connect error)**
   - Connect linked an old OpenSSL build (`0.9.8k`).
   - The local Flask/TLS server had to allow TLS 1.0/1.1 and legacy cipher levels.
   - After that change, `imprint` returned 200.

2. **Event service host unresolved (`result = 6`, Couldn't resolve host name)**
   - The public reference implementation used `prd-msp-keryx.nike.com` as the event service host.
   - That host was mapped explicitly to `127.0.0.1`.

3. **ack-event/config returned 415 or 400**
   - The upstream dummy route called `request.get_json()` on empty or non-JSON bodies without `silent=True`.
   - The local wrapper fixed this by making JSON parsing silent.

## Connect services that returned success

After the fixes, Connect logs showed `result = 0 (No error)` for:

- imprint
- get-events
- get-access-token
- get-cpc-profile
- get-device-prefs
- get-profile
- list-daily-goals
- get-device-info
- set-device-info
- get-sync-params
- daily-summary
- ack-event

Connect final state changed from `ConnectingToInternet` to `DeviceReady`.

## Device-side observed changes

- Setup-before status word from opcode `0x20`: `0c 0c 02 00`
- Setup-after status word: `fc 6f 03 00`
- Name setting (setting 97) read back as ASCII `JOHN`
- RTC remained readable; time persistence depends on the band firmware RTC.
- No BLE advertisement was found in a 15-second scan after setup; no Nike/FuelBand broadcast name or target BLE address appeared.

## Verified result

The user unplugged the USB cable and visually confirmed that the band displays Fuel, steps and time. The activation screen was no longer shown.

## Remaining unknowns

- Connect still treated local `/nikeplus/nikeconnect/config/config.xml` as bad config. This did not block initialization, but the official XML schema was not reversed.
- BLE broadcast/GATT connection is not available in this flow.
- No STM32/DFU firmware rewrite or firmware image patch was attempted. That route carries a brick-risk and was not part of this offline-compatibility repair.

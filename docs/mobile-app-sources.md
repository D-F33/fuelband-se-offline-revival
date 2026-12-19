# Mobile app availability and limits

## Conclusion

- The official FuelBand mobile app existed: iOS first, Android later in 2014. It supported FuelBand SE, Android 4.3+, and Bluetooth Low Energy.
- Nike stopped legacy device and old-app services on **2018-04-30**; App Store and Google Play pages have been removed.
- No verified offline IPA was found in a trusted archive.
- An old Android APK appears on third-party mirrors, but its signature and SHA-256 were not verified. This repository does not bundle or recommend sideloading it without independent integrity checks.
- Even if the old official app were installed, Nike account login, friends, leaderboards and cloud history depend on retired backend services. The local dummy API in this repository reproduces the PC Connect first-sync minimum and does not claim mobile-app compatibility.
- In the tested device, BLE did not advertise after USB setup, so neither an old official app nor a BLE research PoC could establish a GATT connection.

## Public clues found

| Platform | Clue | Status |
|---|---|---|
| Android | Package `com.nike.fb`, old version `1.3.1-77`, `armeabi`, about 19 MB | Third-party mirror only; signature and hash unverified. |
| iOS | Old app later named Nike+ Fuel, App Store ID `493325070` | App Store page removed; no trusted IPA archive found. |
| Open-source PoC | `evilsocket/nikeplus-fuelband-se-reversed` | BLE GATT source only; no release APK. It still requires the band to advertise and complete authentication. |

### BLE identifiers from upstream reverse engineering

- Service UUID: `83cdc410-31dd-11e2-81c1-0800200c9a66`
- Command characteristic: `c7d25540-31dd-11e2-81c1-0800200c9a66`
- Response characteristic: `d36f33f0-31dd-11e2-81c1-0800200c9a66`

## If BLE is investigated later

1. Unplug USB and wake the band with one button press.
2. Scan for 15–30 seconds from phone or PC, looking for the Nike company identifier, target address, or Nike/FuelBand name.
3. If it still does not advertise, the mobile-app path is unavailable. Further work would need USB-side reverse engineering of BLE authentication/broadcast settings, BLE traffic capture, or hardware/DFU analysis.

# Nike+ Connect installer provenance and risk

This repository does **not** bundle the Nike+ Connect installer or any Nike proprietary binary. The notes below record the installer source and local verification performed during the repair.

## Source

- Upstream reference repository: <https://github.com/tiferrei/fuelband>
- Download used during testing: `https://codeload.github.com/tiferrei/fuelband/zip/refs/heads/main`
- Windows executable in that repository: `bin/windows.exe`
- The official Nike download page (`nikeplus.com/setup`) was retired with Nike+ services and no official current download link was confirmed.

## Local verification record

| Item | Recorded value |
|---|---|
| Archive size | 35,510,644 bytes |
| Archive SHA-256 | `2341D1232580C48C48C2B47B1B43780DC4826E2D91DB6E341A9C3C0D56F363C9` |
| Installer size | 18,004,808 bytes |
| Installer SHA-256 | `7C7D80478CAEE0DB8B32E064869EC662195605B66A925159C9A2221F62C6ECF1` |
| Authenticode | Valid at test time |
| Signer | `CN=Nike Inc., OU=Digital Sport, O=Nike Inc., L=Beaverton, S=Oregon, C=US` |
| Product | Nike+ Connect |
| File version | 6.6.34 |
| Architecture/installer | x86, NSIS installer |

## Caveats

- Hash values record the exact files used on 2026-12-19; they do not prove that files downloaded today from the same upstream repository are unchanged.
- The upstream repository's bundled TLS certificate was expired and did not carry a usable SAN for modern validation. This repository regenerates its own local certificate instead of reusing that expired certificate.
- Nike+ Connect is a mid-2010s x86 application. It may depend on old runtime libraries, a helper service, or USB driver compatibility shims on modern Windows.
- This flow only fakes the cloud API needed for PC Connect setup. It does not rewrite band firmware. If an activation lock were enforced entirely inside band firmware without relying on the Connect setup-complete write, the screen would remain locked.

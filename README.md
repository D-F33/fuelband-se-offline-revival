# Nike+ FuelBand SE offline revival

把一台 Nike+ FuelBand SE 从已关停的官方 Nike 云端/手机 App 流程中救回，至少在 USB + Windows Nike+ Connect 的本地伪造后端流程下完成首次初始化，使手环退出“请连接 USB 激活”界面，并显示 Fuel、步数和时间。

> 本次仓库中的离线流程整理、脚本改写和文档由 **Doubao AI 助手** 于 2026-12-19 在用户本机实测后整理；协议逆向、原始 dummy API、BLE PoC 等上游成果归各上游作者所有，见 [References](#references)。

## Tested status

- 设备：Nike+ FuelBand SE，USB `VID 0x11AC / PID 0x317D`，固件 `A0.46.2296a`，协议版本 6。
- 测试系统：Windows 11，`Nike+ Connect 6.6.34.131`，本地 Flask dummy API 监听 HTTP `127.0.0.1:80/3000` 与 HTTPS `127.0.0.1:443`。
- 实测结果：Connect 日志从 `ConnectingToInternet` 进入 `DeviceReady`；用户拔线后肉眼复核，手环可显示 Fuel、步数和时间，激活界面已退出。
- 未验证/未打通：BLE 广播与 GATT 连接、手机离线控制、云端历史、排行榜、LED 自定义图形上传、固件重写/DFU。

## What works in this repository

- 一个自包含的本地 Flask dummy API，返回 Nike+ Connect 首次同步所需的伪 profile、设备、目标、活动事件和配置响应。
- 兼容旧版 Connect 的 TLS 处理：Connect 链接旧 OpenSSL，本地服务允许 TLS 1.0/1.1 并放宽旧 cipher。
- 一个本地自签证书生成脚本和 Windows hosts 映射脚本，把历史 Nike 域名指到 `127.0.0.1`。
- 一个 HidUsb/hidapi USB 探测脚本，用于读取设备状态、RTC、名字、序列号、协议版本和电池等信息（只读探测，不写入）。

## What does not work yet

- **BLE 未广播**：setup 完成后 15 秒扫描未发现目标 BLE 广播，手机 App 或 BLE PoC 无法发起 GATT 连接。
- **官方手机 App 后端已关停**：Nike 于 2018-04-30 停止 legacy 设备和旧版 App 服务；旧 APK/IPA 仅见第三方归档，签名和完整性未核验，本仓库不打包旧 App。
- **公开协议里存在更“激进”的命令线索**，例如 BLE 内存读写、bitmap/图形包上传、bootloader/自检命令；这些来自 evilsocket 的 BLE 逆向研究，本次没有在 USB 侧实现，也没有验证兼容性。
- **固件级修改未尝试**：公开安全论文提到该设备 MCU 固件保护较弱，可通过 DFU 方式重写；这属于变砖风险较高的路线，本仓库不提供固件补丁。

## Quick start

> 需要管理员权限：脚本要改 hosts、导入根证书，并监听 80/443 端口。

1. 安装依赖：

   ```powershell
   pip install -r requirements.txt
   ```

2. 生成本地自签证书（公钥证书可公开，私钥只留在本机，不要上传）：

   ```powershell
   python scripts/make_local_cert.py
   ```

3. 以管理员身份导入证书并写入 hosts：

   ```powershell
   powershell -ExecutionPolicy Bypass -File scripts/setup_local_nike_hosts.ps1
   ```

4. 启动 dummy API：

   ```powershell
   python scripts/run_dummy.py
   ```

5. 安装并运行 Windows Nike+ Connect。本仓库**不打包 Nike 专有安装包**；可复现的来源、签名和哈希记录见 `docs/connect-installer-verify.md`。Connect 识别手环后，让它完成首次同步；最终状态应为 `DeviceReady`。

6. 关闭 Connect，拔下手环，按键唤醒后检查是否显示 Fuel、步数和时间。

## USB probe

在 Connect 关闭、设备驱动绑定为 HidUsb 后运行：

```powershell
python scripts/hid_probe.py
```

有效 HID 特征报告帧格式：

- Report ID：`113`（`0x71`）
- 帧：`[113, len(command)+1, 0xFF, *command]`，特征报告长度 64 字节
- 响应：`get_feature_report(113, 64)`

该脚本只做读取探测；RTC、名字、目标等写入命令应在备份和明确风险评估后再做。

## Files

- `scripts/run_dummy.py`：自包含本地 dummy Nike Connect API。
- `scripts/run_wildcard_dns.py`：临时通配 DNS 兜底脚本；会把所有 A 指到本机，测试完成后不要长期运行。
- `scripts/setup_local_nike_hosts.ps1`：备份并修改 hosts、导入本地证书。
- `scripts/make_local_cert.py`：生成 `certs/local.crt` 和 `certs/local.key`。
- `scripts/hid_probe.py`：HidUsb/hidapi 只读探测。
- `docs/offline-setup.md`：本次离线激活流程、阻塞点和未确认项。
- `docs/mobile-app-sources.md`：旧手机 App 来源、签名/完整性限制和 BLE 现状。
- `docs/connect-installer-verify.md`：Connect 安装包来源、签名、哈希和风险记录。
- `docs/custom-features-research.md`：公开协议/固件研究中暴露的额外命令线索，以及本仓库已实现/未实现边界。

## References

- evilsocket, *Nike+ FuelBand SE BLE Protocol Reversed* and Android PoC:
  - Blog: <https://www.evilsocket.net/2015/01/29/Nike-FuelBand-SE-BLE-Protocol-Reversed/>
  - PoC: <https://github.com/evilsocket/nikeplus-fuelband-se-reversed>
- tiferrei/fuelband：dummy API 参考实现和旧 Connect 安装包来源：<https://github.com/tiferrei/fuelband>
- Security paper describing STM32/DFU firmware analysis of early FuelBand: <http://eecs.ucf.edu/~jinyier/papers/EMBC2016_IoT.pdf>

## Attribution and license note

The offline revival procedure, local scripts rewritten for this repository, and documentation were prepared with Doubao AI assistance on 2026-12-19. Protocol opcodes, BLE UUIDs, memory/graphic command names and original dummy routes come from the cited upstream projects and third-party research; this repository does not claim those upstream findings as original.

Use at your own risk. This is an experimental offline compatibility note for legacy hardware; it is not affiliated with or endorsed by Nike.

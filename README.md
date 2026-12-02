> [!IMPORTANT]
> **本仓库已停止更新并公开存档 / This repository is archived and no longer maintained.**
>
> 原 Desk Mate ESP32-S3 固件已从零重构为干净独立的 **ESP-IDF 6.1** 设备网关仓库，所有后续更新、预编译固件与文档均已迁移至 **Home Mate** 开源生态：
> - **ESP32-S3 设备网关新仓**（一仓三板自适应：3.5" 纸墨屏全双工 S2S + 投屏 / 1.54" 方块屏 / 无屏通用）：**[yes999zc/home-mate-gateway-esp32](https://github.com/yes999zc/home-mate-gateway-esp32)**
> - **Home Mate 核心大脑与控制台**：**[yes999zc/home-mate](https://github.com/yes999zc/home-mate)**
> - **官方网站与全套指引**：**[https://mymate.homes](https://mymate.homes)**
>
> *This fork is archived for historical reference only. Active ESP32-S3 firmware development, prebuilt releases, and documentation have moved to **[yes999zc/home-mate-gateway-esp32](https://github.com/yes999zc/home-mate-gateway-esp32)** (paired with **[yes999zc/home-mate](https://github.com/yes999zc/home-mate)**). Visit **[https://mymate.homes](https://mymate.homes)** for the latest quickstart guides.*

# Desk Mate Firmware (Xiaozhi ESP32 Fork)

[English](#english) | [中文](#中文)

A fork of the open-source **XiaoZhi ESP32** firmware powering
[**Desk Mate / 桌面伙伴**](https://github.com/yes999zc/esp32-voice-entry):
ESP32-S3 board support, paper-and-ink Persona UI, ICM-42607 gravity
auto-rotation, a 240×240 Desk Mate Cube interface, device pairing, and security
hardening. The upstream firmware, board matrix, protocols, and documentation
remain the foundation of this project.

---

## English

### What this fork adds

- **3.5-inch Desk Terminal (`chd-esp32s3-box-lcd35`)**:
  - Persona UI v2: A/B/C/D views, 3-state Hermes server-link indicator
    (Online / Standby / Offline), idle dino strip, 480×150 dino game area, and
    full-screen PNG media preview.
  - **ICM-42607-P IMU 0°/180° auto-rotation**: hardware ST7796/ST7789 flip with
    synchronized LVGL touch rotation, ±500 mg tilt dead-zone + 500 ms poll /
    ~1.0 s debounce, NVS-persisted `auto` / `0` / `180` modes, and MCP tools
    `self.screen.set_rotation` / `self.screen.get_rotation`.
  - Shared I2C timeout/recovery with touch error backoff, left/right tap zones,
    and BOOT key wake.
- **Desk Mate Cube (`nologo/xingzhi-cube-1.54tft-wifi`)**:
  - Streamlined 240×240 companion screen with status, face, confirmed mute
    state, and latest subtitle (see
    [Cube board & button guide](main/boards/nologo/xingzhi-cube-1.54tft-wifi/README-desk-mate.md)).
- **Security & reliability hardening**:
  - Private device pairing token for WebSocket bearer authentication (public
    releases ship unpaired with placeholder OTA URL `rui-ota.invalid`).
  - Acknowledged remote wake, fail-closed boot-time mute sync, UTC+TZ OTA clock
    handling, and strict bounds checking on OTA upgrades, `preview_image`, and
    WebSocket frames.

It is a firmware fork, not a replacement for upstream. Upstream supports many
more chips, boards, transports, and languages.

### Companion service

Run the voice service, browser console (`/admin`), and device pairing helper
from [**yes999zc/esp32-voice-entry**](https://github.com/yes999zc/esp32-voice-entry).

### Build

Requirements: ESP-IDF `release/v6.1` (minimum v6.0.1), Python 3, and the
repository's build script.

```bash
source /path/to/esp-idf/export.sh
python3 scripts/build.py chd/chd-esp32s3-box --name chd-esp32s3-box-lcd35 --language zh-CN
# Or for Desk Mate Cube:
python3 scripts/build.py nologo/xingzhi-cube-1.54tft-wifi --name desk-mate-cube --language zh-CN
```

The build produces `build/merged-binary.bin` (full flash image),
`build/xiaozhi.bin` (application image), and `build/generated_assets.bin`.
Release assets and SHA-256 manifests are attached to the GitHub releases.

### Releases

Each release is cut from this fork's `main` and pinned by tag. See the
[releases](https://github.com/yes999zc/xiaozhi-esp32/releases) page for the
latest firmware images and SHA-256 manifests.

### Acknowledgements

This fork would not exist without:

- [78/xiaozhi-esp32](https://github.com/78/xiaozhi-esp32) — the upstream
  firmware and all of its maintainers and contributors.
- [ESP-IDF](https://github.com/espressif/esp-idf), [LVGL](https://lvgl.io/),
  [ESP-SR](https://github.com/espressif/esp-sr), and the other open-source
  components used by the firmware.
- The XiaoZhi community for protocol documentation, board examples, and
  testing feedback.

The original upstream README and documentation are preserved in
[README_UPSTREAM.md](README_UPSTREAM.md); upstream license and attribution
remain in effect.

### License

MIT. See [LICENSE](LICENSE) and the upstream license notices.

---

## 中文

### 项目简介

这是开源 **小智 ESP32** 固件的 [**Desk Mate / 桌面伙伴**](https://github.com/yes999zc/esp32-voice-entry)
定制分支，聚焦桌面 ESP32-S3 终端：板级支持、纸墨风格人格化 UI、ICM-42607
重力感应自动旋转、240×240 Desk Mate Cube 界面、设备令牌配对以及安全加固。上游固件、
板卡矩阵、协议和文档仍然是本项目的基础。

### 本分支增加的内容

- **3.5 英寸桌面终端（`chd-esp32s3-box-lcd35`）**：
  - 人格化 UI v2：A/B/C/D 视图、Hermes 三态链路指示器（在线 / 待机 / 离线）、空闲恐龙条、480×150 恐龙游戏区与全屏 PNG 媒体预览。
  - **ICM-42607-P 重力感应 0° / 180° 自动旋转**：基于 LVGL 9 硬件翻转屏幕并自动同步触控坐标，支持 ±500 mg 倾角死区与 500 ms 轮询 / ~1.0 s 防抖、NVS 持久化 `auto` / `0` / `180` 模式，以及 MCP 工具 `self.screen.set_rotation` / `self.screen.get_rotation`。
  - 共享 I2C 超时保护、故障恢复与触摸错误退避，左右分区点击与 BOOT 键短按唤醒。
- **Desk Mate Cube（`nologo/xingzhi-cube-1.54tft-wifi`）**：
  - 专为 240×240 屏幕设计的简洁伙伴界面（连接状态、表情、确认态静音标识、最新字幕，详见[Cube 板型与按键说明](main/boards/nologo/xingzhi-cube-1.54tft-wifi/README-desk-mate.md)）。
- **安全与稳定性加固**：
  - WebSocket 设备配对令牌鉴权（公开镜像均未配对且使用占位 OTA 地址 `rui-ota.invalid`）。
  - 带回执的远程唤醒、启动期静音 fail-closed 同步、UTC + 时区时钟设置，以及 OTA 升级、`preview_image` 与 WebSocket 帧长度边界校验。

这是固件分支，不是对上游的替代。上游支持更多芯片、板卡、传输方式和语言。

### 配套服务端

配套语音服务、网页控制台（`/admin`）和设备配对工具见
[**yes999zc/esp32-voice-entry**](https://github.com/yes999zc/esp32-voice-entry)。

### 构建

依赖：ESP-IDF `release/v6.1`（最低 v6.0.1）、Python 3，以及仓库自带的构建脚本。

```bash
source /path/to/esp-idf/export.sh
python3 scripts/build.py chd/chd-esp32s3-box --name chd-esp32s3-box-lcd35 --language zh-CN
# 或构建 Desk Mate Cube：
python3 scripts/build.py nologo/xingzhi-cube-1.54tft-wifi --name desk-mate-cube --language zh-CN
```

产物包括 `build/merged-binary.bin`（完整刷机镜像）、`build/xiaozhi.bin`
（应用镜像）和 `build/generated_assets.bin`。发布时会把镜像和 SHA-256 清单附到
GitHub Release。

### 发布

每次发布都从本分支 `main` 切出，并用 tag 固定。最新镜像和清单见
[Releases](https://github.com/yes999zc/xiaozhi-esp32/releases)。

### 致谢

本分支建立在以下开源工作之上：

- [78/xiaozhi-esp32](https://github.com/78/xiaozhi-esp32)：上游固件及其所有
  维护者和贡献者。
- [ESP-IDF](https://github.com/espressif/esp-idf)、[LVGL](https://lvgl.io/)、
  [ESP-SR](https://github.com/espressif/esp-sr)，以及固件使用的其他开源组件。
- 小智社区：协议文档、板卡示例和测试反馈。

上游 README 和文档保留在 [README_UPSTREAM.md](README_UPSTREAM.md)，上游许可证
与署名继续有效。

### 许可证

MIT，见 [LICENSE](LICENSE) 及上游许可证声明。

![MAXSUN B760ITX D4 · Core i5-12490F · Radeon RX 5500 XT · macOS Tahoe](assets/b760.svg)

# 铭瑄终结者 B760ITX D4 黑苹果 EFI

[**下载最新构建包**](https://github.com/wyfhbb/MAXSUN-B760ITX-D4-Hackintosh/releases/latest)　·　[首次安装](#首次安装)　·　[硬件状态](#硬件状态)　·　[USB 映射](#usb-映射)　·　[双系统](linux/README.md)　·　[驱动来源](THIRD_PARTY.md)

> [!WARNING]
> **首次启动前务必洗三码。** 机型选 `MacPro7,1`。序列号、MLB、SystemUUID 和 ROM 在仓库里全部留空。
> 首次安装用 `--new` 在本机生成，已有可用三码请用 `--reuse`。不要共用别人的三码，也不要公开生成后的配置。
>
> **请复制构建后的 `dist/EFI`。** 仓库根目录的 `EFI` 是模板，不能直接启动。

这套配置在铭瑄 MS-Terminator B760ITX D4 上安装并运行了 **macOS Tahoe 26.7.4（25G429）**。基于 OpenCore 1.0.8，针对 i5-12490F 的调频、背板 USB、AX211 和可选的 NixOS 双启动做了定制。

## 首次安装

准备一只可用的 U 盘和一份现有 EFI 备份。下载 [Release](https://github.com/wyfhbb/MAXSUN-B760ITX-D4-Hackintosh/releases/latest) 中的构建包，解压到普通目录。在 Windows、macOS 或 Linux 的 x86-64 环境使用 Python 3.9 以上版本，无需安装 Python 第三方库。

1. 找到**有线网卡的物理 MAC 地址**。Windows 用 `getmac /v`，macOS 用 `networksetup -listallhardwareports`，Linux 用 `ip link`。选板载 RTL8125 的地址，避开 Wi-Fi 随机地址和虚拟网卡。
2. Windows 双击 `Build.cmd`，macOS 可在终端运行 `bash Build.command`。也可以在解压目录直接运行下方命令。提示时输入 MAC 地址，支持 12 位十六进制或带冒号、短横线的写法。
3. 看到五份配置均显示 `ocvalidate OK` 后，将 **`dist/EFI` 整个目录**复制到测试 U 盘的 EFI 分区。检查路径为 `EFI/BOOT/BOOTX64.EFI`，避免多套一层 EFI。
4. 另行准备 [Apple 恢复环境](https://dortania.github.io/OpenCore-Install-Guide/installer-guide/)。开机按 F11 选择 U 盘的 UEFI 启动项。在 OpenCore 菜单按 **空格**显示恢复环境。仅有引导文件时不会出现安装镜像。
5. 安装期间保持默认的 Install 配置。进桌面并确认硬件正常后，将 `dist/Profiles/Daily.plist` 复制为测试 EFI 分区内的 `EFI/OC/config.plist`，再验证一次。确认能独立引导后再考虑迁移到硬盘。

```bash
# Windows
py -3 build.py --new

# macOS / Linux
python3 build.py --new
```

构建器按 [锁定清单](sources.lock.json) 下载上游文件并验证 SHA-256，首次约 120 MB。它只在本地整理文件，**不会分区、挂载磁盘、写主板启动项或重启**。仓库不含 macOS 安装镜像。

### 三码与升级

`--new` 调用 OpenCore 随附的 macserial 生成匹配的序列号和主板序列号，在本机生成 UUID，并把有线 MAC 转成 6 字节 ROM。五套配置共用这一组身份。生成工具不能保证序列号没有被真实设备使用，登录 Apple 账户前请按 [Dortania 的 iServices 指南](https://dortania.github.io/OpenCore-Post-Install/universal/iservices.html) 核对。

| `PlatformInfo → Generic` | 内容 |
| --- | --- |
| `SystemProductName` | 保持 `MacPro7,1`，USBMap 也按该机型匹配 |
| `SystemSerialNumber` | 系统序列号 |
| `MLB` | 与序列号配套的主板序列号 |
| `SystemUUID` | 这台设备独有、长期保留的 UUID |
| `ROM` | 6 字节 Data，取自本机有线网卡 |

已经有自己可用的 MacPro7,1 配置时，把旧文件放在仓库外，按实际路径替换下方的 `../old.plist`。工具只复用上述四个身份字段，保留新版的硬件设置。

```bash
python3 build.py --reuse ../old.plist --profile Daily --output dist-next
```

默认不覆盖已有目录。再次构建请用 `--output` 指定新目录。**升级、切换配置和排错时不要反复洗三码。** 使用其他 SMBIOS 的用户需要自行核对 CPU、USB 机型匹配和电源策略。

## 硬件状态

| 部件 | 实机配置 | 验证范围 |
| --- | --- | --- |
| 主板 | MS-Terminator B760ITX D4 · E1.8G | AMI 5.27，2023-06-26，UEFI 启动 |
| 处理器 | Intel Core i5-12490F | 6 核 12 线程，CPU 全名、XCPM 调频、睿频正常 |
| 内存 | 2 × 16 GB DDR4-3200 | 系统识别 32 GB，内存复制校验通过 |
| 显卡 | Radeon RX 5500 XT 8 GB | Metal 3，DP 1920×1080 @ 240 Hz，详见下方已知问题 |
| 存储 | 梵想 S500Pro 512 GB | APFS 系统盘，TRIM 和 SMART 正常 |
| 无线 | Intel AX211 | 5 GHz Wi-Fi 可用。当前构建的 AWDL 受限 |
| 蓝牙 | AX211，内置 HS14 | 控制器开启，固件和地址正常，未验证外设配对 |
| 网口 | Realtek RTL8125 | 驱动已加载，提供 2.5 GbE 模式，未实测吞吐 |
| 声卡 | Realtek ALC897 | SimpleHDA 布局 66，系统列出输入和输出，未实测录放音 |
| 睡眠 | USB 键鼠唤醒 | 安装调试期间成功恢复桌面和网络，最终调频版未做长时间循环验证 |

> [!IMPORTANT]
> **核对主板、CPU 和接线后再使用。** i5-12490F 没有核显，显示器接独显。SSDT-PLUG-ALT 的处理器编号和 CPUFriendAlt 的调频表针对这颗 CPU。不同 CPU、DDR5 版主板、不同 BIOS 或带前置 USB 的机箱需要单独适配。

### BIOS 与启动排错

- 使用 UEFI，关闭 CSM、Fast Boot、固件 Secure Boot 和 Re-Size BAR。SATA 使用 AHCI，建议启用 Above 4G Decoding 和 XHCI Hand-off。已有其他操作系统时，先确认其磁盘模式和启动要求。
- 本板在恢复环境启动早期发生过写保护异常。实机保留 `EnableWriteUnprotector` 后通过该阶段。此项涉及固件写保护，见 [OpenCore 说明](https://github.com/acidanthera/OpenCorePkg/blob/1.0.8/Docs/Configuration.tex#L1621-L1634)。不要把这项经验直接套用到其他固件。
- 配置保留 SIP，恢复镜像要求签名。安装器或恢复环境不显示时，先按空格，再检查镜像文件和分区。遇到启动错误，先用 Install 记录详细日志。保留可绕过 OpenCore 的原系统启动项。

## USB 映射

[USBMap.kext](EFI/OC/Kexts/USBMap.kext/Contents/Info.plist) 按后置接口逐口测试制作。共启用 **9 个 XHCI 逻辑端口**。板载集线器让四个 USB 3 Type-A 共用一对上行端口。

| 接口 | USB 2 路径 | SuperSpeed 路径 | 说明 |
| --- | --- | --- | --- |
| 后置 Type-C × 1 | HS01 | SS01 | 正反插共用 SS01 |
| 后置 USB 3 Type-A × 4 | HS02 | SS02 | 板载 ASM107x 集线器，上行按内置处理 |
| 后置 USB 2 Type-A × 4 | HS05–HS08 | — | 四个独立物理接口 |
| 内置蓝牙 | HS14 | — | 连接器类型 255 |

没有接机箱前面板。需要前置接口时请重新测量和定制，勿直接打开全部端口。`port-count` 的 18 是最高端口编号，实际启用数为 9。

## 调频实测

原始配置在单核测试时经常停留在约 3.6 GHz。本机的五档表有两个 QoS 上限超出范围。修正后，再将向量里的 `hwp` 改为 `off`，保留 XCPM 动态调频。构建时会检查原始向量和输出的哈希，避免误改其他 CPU 的数据。

| 同机同版本 | 调校前 | 调校后 | 提升 |
| --- | ---: | ---: | ---: |
| Geekbench 6.7.3 单核 | 1324 | **2320** | 75.2% |
| Geekbench 6.7.3 多核 | 5325 | **9729** | 82.7% |
| 7-Zip 26.06 单线程 | 3950 MIPS | **6048 MIPS** | 53.1% |
| 7-Zip 26.06 十二线程 | 28247 MIPS | **47971 MIPS** | 69.8% |

[Geekbench 调校前](https://browser.geekbench.com/v6/cpu/19608984) · [调校后](https://browser.geekbench.com/v6/cpu/19609052)

日用版重启后，12 线程连续负载 60 秒，六核平均约 3.99 GHz。单线程短时采样最高约 4.51 GHz，未观察到标称的 4.60 GHz。以上是这一台机器的测量值。

## 配置选择

| 文件 | 适用场景 |
| --- | --- |
| `Install.plist` | 默认。保留详细启动日志、无线、蓝牙和声卡 |
| `Daily.plist` | 日常使用，取消启动跑码 |
| `Update.plist` | 保留 Wi-Fi，暂停蓝牙相关扩展，升级前先测试 |
| `Wired.plist` | 暂停 Wi-Fi 和蓝牙，使用有线网卡排错 |
| `Rescue.plist` | 精简驱动，停用可选调频、音频、无线和部分图形扩展 |

Install 与 Daily 对应实机成功启动的设置。另三份通过配置校验，未逐一实机启动。切换时只用**本次生成**的 `dist/Profiles` 文件，先备份原配置。

### 双系统与菜单

默认不添加其他人的 Linux 磁盘路径。使用 NixOS 的 GRUB 2 时，按 [Linux 引导说明](linux/README.md) 用自己的 EFI 分区 FAT UUID 生成 `Linux.efi`，再把 `--linux Linux.efi` 传给构建器。重新构建也要带上该参数。

定制 [OpenCanopy](picker/README.md) 在常规菜单等待 30 秒。尚无记录时优先 macOS，普通回车确认后记住所选系统。按键会取消本轮倒计时。安装器、辅助项和一次性启动保留上游逻辑。Linux 跳转和 macOS 启动均已在原机使用，双向记忆另经虚拟机验证。实机跨系统记忆仍待进一步验证。

### 可选参数

| 参数 | 作用 |
| --- | --- |
| `--stock` | 使用同版本官方 OpenCanopy，取消定制记忆功能 |
| `--goldengate` | 使用 GoldenGate，跳过原主题包下载 |
| `--offline --cache ./archives` | 仅使用指定目录内按清单命名的原始 ZIP |
| `--profile Daily` | 构建时直接选中日用版 |
| `--template` | 仅供检查，生成未填身份的文件，不能直接使用 |

## 已知问题

- **隔空投送**　当前 ForbiddenItlwm 在 25G429 上报告 AWDL 构建号未经验证。普通 Wi-Fi 可用，隔空投送受限，随航和接力未验证。详见 [上游支持表](https://github.com/retropineaple/ForbiddenItlwm/blob/v0.7.0-beta.4/docs/INSTALL.md)。
- **Metal 人脸检测**　[Geekbench 6 Metal](https://browser.geekbench.com/v6/compute/7019505) 的人脸检测有吞吐量但结果校验失败，得 0 分，影响总分。[OpenCL](https://browser.geekbench.com/v6/compute/7019508) 八项均通过，苹果 Vision 的独立 GPU 人脸检测样例也通过。原因未定。
- **声音输出**　默认可能选中 DP 显示器。使用背板音频时，在系统设置中选择内建输出。

## 项目与许可

[ACPI 源码](ACPI/) · [OpenCanopy 补丁及测试](picker/) · [驱动下载地址和 SHA-256](sources.lock.json) · [第三方说明](THIRD_PARTY.md)

项目原创构建脚本和文档采用 [MIT](LICENSE)。OpenCore、配套资源、固件、内核扩展和其他上游材料保留各自许可。感谢 Acidanthera、Dortania、OpenIntelWireless 及各驱动维护者。

反馈问题时请注明 CPU、主板版本、BIOS、macOS 构建号、所用配置及复现步骤。贴图或提交日志前，请遮盖三码、ROM、网卡地址和磁盘 UUID。

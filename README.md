![MAXSUN B760ITX D4 · Core i5-12490F · Radeon RX 5500 XT · macOS Tahoe](assets/b760.svg)

# 铭瑄终结者 B760ITX D4 黑苹果 EFI

[**⬇ 下载完整 EFI · v1.0.1**](https://github.com/wyfhbb/MAXSUN-B760ITX-D4-Hackintosh/releases/download/v1.0.1/MAXSUN-B760ITX-D4-Full-EFI-OC108-v1.0.1.zip)　·　[所有版本](https://github.com/wyfhbb/MAXSUN-B760ITX-D4-Hackintosh/releases)　·　[首次安装](#首次安装)　·　[硬件状态](#硬件状态)　·　[USB 映射](#usb-映射)　·　[已知问题](#已知问题)

> [!WARNING]
> **首次启动前务必洗三码，机型选 `MacPro7,1`。** 完整包已清空序列号、MLB、SystemUUID 和 ROM。请在 `EFI/OC/config.plist` 中填入自己的四项数据。已有稳定使用的同机型身份，升级时沿用原值。请勿公开填写后的配置。

这套配置在铭瑄 MS-Terminator B760ITX D4 上安装并运行了 **macOS Tahoe 26.7.4（25G429）**。基于 OpenCore 1.0.8，针对 i5-12490F 的调频、背板 USB、AX211 和可选的 NixOS 双启动做了定制。

## 启动主题

![OpenCanopy 启动菜单，蓝白光环与水面倒影背景，中央并列 macOS 和 Linux 图标](assets/opencanopy.png)

*OpenCanopy 在 QEMU 中的双系统测试截图。完整包已启用这套背景和图标。图中的 Linux 入口需要[按自己的磁盘单独配置](linux/README.md)。*

主题沿用 [UM480XT 项目](https://github.com/wyfhbb/Minisforum-UM480XT-hackintosh/releases/tag/1.0) 的 `windows11` 资源。首次默认选中 macOS，之后记住上次选择。等待 30 秒自动启动，按空格可展开恢复等辅助项。

## 首次安装

1. 下载上面的 **Full-EFI** 压缩包并解压。OpenCore、ACPI、15 个 kext、USB 定制和图形主题均已放好，**无需构建或运行脚本**。GitHub 自动生成的 `Source code` 和仓库根目录里的 `EFI` 仅供开发使用。
2. 用 [GenSMBIOS](https://github.com/corpnewt/GenSMBIOS) 为 `MacPro7,1` 生成一组身份。用 [ProperTree](https://github.com/corpnewt/ProperTree) 打开解压后的 `EFI/OC/config.plist`，按下表填写 `PlatformInfo → Generic`，保存即可。无需再做 OC Snapshot。
3. 备份原有 EFI。在测试 U 盘的 EFI 分区根目录放入整个 **`EFI` 文件夹**，确认路径为 `EFI/BOOT/BOOTX64.EFI`，避免多套一层。说明和许可文件留在电脑上即可。
4. 全新安装需另备 [macOS 安装介质或恢复环境](https://dortania.github.io/OpenCore-Install-Guide/installer-guide/)。开机按 F11 选 U 盘的 UEFI 启动项，进 OpenCore 后按 **空格** 显示恢复项。已有系统可直接选 macOS。确认能独立启动后再迁移到硬盘，保留原有系统的引导文件。

### 三码与 ROM

| `PlatformInfo → Generic` | 类型 | 填写方法 |
| --- | --- | --- |
| `SystemProductName` | String | 保持 `MacPro7,1`，USBMap 按该机型匹配 |
| `SystemSerialNumber` | String | GenSMBIOS 输出的 Serial |
| `MLB` | String | 同一组的 Board Serial |
| `SystemUUID` | String | 同一组的 SmUUID |
| `ROM` | **Data** | 本机板载有线网卡的 MAC 地址，去掉分隔符，12 位十六进制，合计 6 字节 |

有线网卡选 Realtek RTL8125，避开 Wi-Fi 随机地址和虚拟网卡。Windows 用 `getmac /v`，macOS 用 `networksetup -listallhardwareports`，Linux 用 `ip link`。**ROM 保持 Data 类型。** 登录 Apple 账户前请参考 [Dortania 的 iServices 指南](https://dortania.github.io/OpenCore-Post-Install/universal/iservices.html) 核对。升级时仅迁移自己的四项身份，保留新版的硬件设置。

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
- 配置保留 SIP，恢复镜像要求签名。安装器或恢复环境不显示时，先按空格，再检查镜像文件和分区。需要查看启动过程时，可临时在已有的 `boot-args` 后追加 ` -v`。保留可绕过 OpenCore 的原系统启动项。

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

## 双系统与菜单

完整包默认引导 macOS，不含绑定特定硬盘的 Linux 跳转程序。使用 NixOS 的 GRUB 2 时，按 [Linux 引导说明](linux/README.md) 用自己的 EFI 分区 FAT UUID 生成 `Linux.efi`，再把 `--linux Linux.efi` 传给构建器。重新构建也要带上该参数。

定制 [OpenCanopy](picker/README.md) 在常规菜单等待 30 秒。尚无记录时优先 macOS，普通回车确认后记住所选系统。按键会取消本轮倒计时。安装器、辅助项和一次性启动保留上游逻辑。Linux 跳转和 macOS 启动均已在原机使用，双向记忆另经虚拟机验证。实机跨系统记忆仍待进一步验证。

## 可选构建工具

**已经下载完整 EFI 的用户可以跳过本节。** 完整包只有一份日用版 `EFI/OC/config.plist`。需要生成多份排错配置、添加 Linux 或复核上游文件时，可另行下载 [项目源码](https://github.com/wyfhbb/MAXSUN-B760ITX-D4-Hackintosh/archive/refs/tags/v1.0.1.zip)。

在 x86-64 版 Windows、macOS 或 Linux 使用 Python 3.9 及以上版本。Windows 可双击 `Build.cmd`，macOS 可运行 `bash Build.command`，也可在源码目录运行以下命令。首次构建按 [锁定清单](sources.lock.json) 下载约 120 MB 的上游文件并验证 SHA-256。

```bash
# 新装时选一种，按提示输入有线网卡 MAC 地址
py -3 build.py --new                 # Windows
python3 build.py --new               # macOS / Linux

# 已有自己的 MacPro7,1 配置时，改用这条命令复用身份
python3 build.py --reuse ../old.plist --profile Daily --output dist-next
```

构建器只在本机整理文件。`--new` 使用 macserial 生成一对序列号，同时生成 UUID 并将网卡地址转为 ROM。五套配置共用这一组身份。默认输出目录是 `dist`，复制其中的 `EFI` 到测试盘。用 `--output` 指定其他目录时，路径也要相应调整。

| 文件 | 适用场景 |
| --- | --- |
| `Install.plist` | 构建器默认。保留详细启动日志、无线、蓝牙和声卡 |
| `Daily.plist` | 完整 EFI 包使用此配置，关闭详细启动日志 |
| `Update.plist` | 保留 Wi-Fi，暂停蓝牙相关扩展，升级前先测试 |
| `Wired.plist` | 暂停 Wi-Fi 和蓝牙，使用有线网卡排错 |
| `Rescue.plist` | 精简驱动，停用可选调频、音频、无线和部分图形扩展 |

Install 与 Daily 对应实机成功启动的设置。另三份通过配置校验，未逐一实机启动。切换时只用**本次生成**的 `dist/Profiles` 文件，先备份原配置。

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

完整包的 `Licenses/` 目录附有第三方声明和来源。对应的部分上游源码单独列在 [Release](https://github.com/wyfhbb/MAXSUN-B760ITX-D4-Hackintosh/releases/tag/v1.0.1) 的 `Third-Party-Sources` 附件中，正常使用只下载 Full-EFI 即可。

项目原创构建脚本和文档采用 [MIT](LICENSE)。OpenCore、配套资源、固件、内核扩展和其他上游材料保留各自许可。感谢 Acidanthera、Dortania、OpenIntelWireless 及各驱动维护者。

反馈问题时请注明 CPU、主板版本、BIOS、macOS 构建号、所用配置及复现步骤。贴图或提交日志前，请遮盖三码、ROM、网卡地址和磁盘 UUID。

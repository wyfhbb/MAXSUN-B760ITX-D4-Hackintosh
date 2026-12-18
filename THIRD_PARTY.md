# 来源与复现

项目原创脚本和文档采用 [MIT](LICENSE)。以下文件及下载项保留上游各自的版权和许可，根目录的 MIT 许可不改变它们的授权范围。

## 仓库中包含的材料

- OpenCorePkg 1.0.8 的配置结构和 SSDT 示例来自 [OpenCorePkg](https://github.com/acidanthera/OpenCorePkg/tree/1.0.8/Docs)。板级调整见 [ACPI](ACPI/) 和 [USBMap](EFI/OC/Kexts/USBMap.kext/Contents/Info.plist)。
- 定制的 `EFI/OC/Drivers/OpenCanopy.efi` 是基于 [OpenCorePkg 1.0.8](https://github.com/acidanthera/OpenCorePkg/tree/6fe4d15cb66596d99d8cfedce69d8fc6dad71886) 的 X64 RELEASE 构建。菜单入口原作版权归 Download-Fritz（2018–2019）。本项目的菜单修改按对应的 BSD-3-Clause 条款提供。见 [补丁](picker/OpenCanopy-last-os.patch)、[构建方法](picker/README.md)、[OpenCore 许可](picker/OpenCorePkg-LICENSE.txt) 和 [AUDK 许可](picker/AUDK-LICENSE.txt)。
- 公开副本仅对实机版驱动的 CodeView 编译路径做了[归一化](picker/normalize.py)。代码、只读数据、数据和重定位段均未改变。公开版 SHA-256 为 `443937fec9305534d229ce25e12e76a1a380ef054a4efa2c737d6292ded7f86b`。可选 `--stock` 使用官方同版本驱动。

## 完整包与构建器使用的组件

完整 URL、压缩包散列和成员路径以 [sources.lock.json](sources.lock.json) 为准。构建器按清单提取需要的文件，不会把其他 EFI 的 config.plist、启动器或身份写入生成目录。上游压缩包只保存在本地缓存，请勿将缓存或个性化的构建结果提交到 Git。

| 来源 | 固定版本或参考 | 用途 |
| --- | --- | --- |
| [OpenCorePkg](https://github.com/acidanthera/OpenCorePkg/releases/tag/1.0.8) | 1.0.8 | BOOTX64、OpenCore、OpenRuntime、ocvalidate、macserial 和可选原版 OpenCanopy |
| [OcBinaryData](https://github.com/acidanthera/OcBinaryData/tree/c97da35bc2e0f3905c70a99c9e0ff22435cbf0a7) | c97da35 | 字体、标签、GoldenGate 和 [HfsPlus](https://github.com/acidanthera/OpenCorePkg/blob/1.0.8/Docs/Configuration.tex#L6582-L6585) |
| [Lilu](https://github.com/acidanthera/Lilu) · [VirtualSMC](https://github.com/acidanthera/VirtualSMC) | 1.7.2 · 1.3.8 | 插件基础、SMC 与处理器传感器 |
| [WhateverGreen](https://github.com/acidanthera/WhateverGreen) · [RestrictEvents](https://github.com/acidanthera/RestrictEvents) | 1.7.1 · 1.1.6 | 图形、机型与处理器显示 |
| [CPUFriend](https://github.com/acidanthera/CPUFriend) · [RKL 数据来源](https://github.com/dortania/bugtracker/issues/190) | 1.3.0 · 固定附件 | 由构建脚本在本地修正 QoS 上限与 hwp，再验证输出 |
| [NVMeFix](https://github.com/acidanthera/NVMeFix) · [LucyRTL8125Ethernet](https://github.com/Mieze/LucyRTL8125Ethernet) | 1.1.3 · 1.2.4 | NVMe 和有线网卡 |
| [SimpleHDA](https://github.com/laobamac/SimpleHDA/releases/tag/v1.0.3) | Tahoe 1.0.3 | ALC897，布局 66 |
| [IntelBluetoothFirmware](https://github.com/OpenIntelWireless/IntelBluetoothFirmware) · [BrcmPatchRAM](https://github.com/acidanthera/BrcmPatchRAM) | 2.4.0 · 2.7.2 | Intel 蓝牙固件与 BlueToolFixup |
| [ForbiddenItlwm](https://github.com/retropineaple/ForbiddenItlwm/releases/tag/v0.7.0-beta.4) | 0.7.0-beta.4 · BTLEAdvFixup 0.9.13 | 仅提取 Tahoe 版 |
| [Memtest86+](https://www.memtest.org/) | 9.10 | x86-64 离线内存测试 |
| [UM480XT](https://github.com/wyfhbb/Minisforum-UM480XT-hackintosh/releases/tag/1.0) | 1.0 | 仅提取 windows11 目录中选定的 28 个图标和背景文件，原美术作者未核实，可用 `--goldengate` 跳过 |

HfsPlus 和 [SimpleHDA 的部分组件](https://github.com/laobamac/SimpleHDA/blob/v1.0.3/NOTICE.md)包含 Apple 专有材料。Intel 固件另有 [Wi-Fi 条款](https://github.com/retropineaple/ForbiddenItlwm/blob/v0.7.0-beta.4/iwlwifi-firmware-license) 和 [蓝牙条款](https://github.com/OpenIntelWireless/IntelBluetoothFirmware/blob/v2.4.0/iwlwifi-firmware-license)。请阅读并遵守适用的上游条款。

[完整 EFI 包](https://github.com/wyfhbb/MAXSUN-B760ITX-D4-Hackintosh/releases/tag/v1.0.1) 已包含日用版所需的驱动和资源，包括 HfsPlus 和 SimpleHDA。随包的 `Licenses/` 保存来源、可获得的许可和版权声明。部分版本对应的源码随同一版 Release 单独提供。本项目的 MIT 许可仅适用于原创脚本和文档。包内不含 macOS 恢复镜像、个人机型身份、Linux 磁盘标识或构建工具。

## 核对输出

默认构建将 17 个归档缓存在 `.cache/`，仅在 SHA-256 匹配后使用。若校验失败，先检查网络和发布地址，确认变更原因后再更新清单。手动下载时请把文件保存为清单最外层的键名。离线复核可运行以下命令，输出只供检查。

```bash
python3 build.py --template --offline --cache .cache --output dist-check
python3 tests/check.py dist-check
```

构建不上传机型身份。选择 `--new` 时调用本机的 macserial。若重新生成或替换 CPU 表、ACPI、无线补丁或定制驱动，请保留可独立启动的旧 EFI，先在 U 盘上验证。

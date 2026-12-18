# OpenCanopy 1.0.8 记住上次选择

这个补丁只修改 [OpenCanopy 的菜单入口](https://github.com/acidanthera/OpenCorePkg/blob/6fe4d15cb66596d99d8cfedce69d8fc6dad71886/Platform/OpenCanopy/OcBootstrap.c)。适用于一个内置 macOS 和一个可选的 [Linux 工具项](../linux/README.md)。官方 OpenCore.efi 和 OpenRuntime.efi 保持原样。

常规菜单首次优先选 macOS。用回车或鼠标确认系统时，驱动将所选项记入 OpenCore 厂商 GUID 下的单字节 NVRAM 变量 `B760LastOS`，其中 `01` 表示 macOS，`02` 表示 Linux。记录的是选择，无法反映系统最终有没有启动成功。倒计时结束、重复选择、刷新菜单时均不写入。

检测到 BootNext、安装器或展开辅助菜单时，保留原生选择，不更新记录。记录无效时优先选 macOS，找不到对应系统时沿用 OpenCore 的可用默认项。补丁自身不写 BootOrder，Ctrl+Enter 的原生逻辑保留。

## 使用与回退

- 启用 `EFI/OC/Drivers/OpenCanopy.efi`，将 `Misc → Boot` 中的 `PickerMode` 设为 `External`、`ShowPicker` 和 `HideAuxiliary` 设为真，`Timeout` 设为 `30`。启用 `Misc → Security → AllowSetDefault`。跨重启记忆依赖固件保存 NVRAM。
- Linux 项必须是 `Misc → Tools` 中名称为 `Linux`、路径为 `Linux.efi` 的工具。没有 Linux 时无需创建该项。
- 换回同版本官方 OpenCanopy.efi 即可停用记忆。升级 OpenCore 时请同步更新驱动，先核对新版菜单接口。

## 从源码构建

在 x86-64 Linux 的仓库根目录运行，路径不要含空格。需要 Python 3.9+、Bash、curl、GNU tar、patch、GCC 和标准 C 开发头文件。完整构建还需 GNU Make、binutils、NASM、uuid 开发头文件、which 与 ACPICA 工具。参考环境使用 GCC 14、Python 3.13 和 NASM 3.02。

```sh
python3 picker/build-picker.py --test
python3 picker/build-picker.py
python3 picker/normalize.py OpenCanopy.efi OpenCanopy-public.efi
```

第一条只取 OpenCorePkg 并用模拟固件测试补丁中的 C 代码。覆盖双向切换、超时、安装器、辅助项、BootNext、记录损坏和缺少 Linux 等情形，测试不会读写真实 NVRAM。第二条包含这些测试，只构建 X64 RELEASE 的 OpenCanopy，校验 PE 类型和记忆标记后在当前目录生成 `OpenCanopy.efi`，不覆盖现有文件，也不自动替换模板。第三条可选，将未签名驱动中 NB10 记录的绝对路径缩短为模块名，便于分享。仅支持本次构建使用的 AUDK 调试段结构。

[sources.lock](sources.lock) 固定了 [OpenCorePkg 1.0.8](https://github.com/acidanthera/OpenCorePkg/tree/6fe4d15cb66596d99d8cfedce69d8fc6dad71886)、[AUDK](https://github.com/acidanthera/audk/tree/0672a009e9ca85753d240324d761341adf0291b3) 和子模块。每行依次是归档 SHA-256、仓库、提交、解压目录与文件名。默认从 GitHub 下载并校验。使用 `--cache 归档目录` 可完全离线构建。编译器版本差异可能导致产物哈希不同。上游许可见 [OpenCorePkg](OpenCorePkg-LICENSE.txt) 和 [AUDK](AUDK-LICENSE.txt)。

# 可选的 NixOS GRUB 引导项

默认不启用 Linux。仅安装 macOS 时跳过本目录即可。这里适用于 x86-64 UEFI 和 GPT，Linux 的 FAT 系统分区上应已有以下任意一种文件，路径从该分区根目录算起。

- 优先启动 `/EFI/NixOS-boot/grubx64.efi`。
- 若上述启动器缺失或返回，则尝试读取 `/grub/grub.cfg`。备用配置所需的模块要与生成镜像的 GRUB 兼容。

其他目录布局、systemd-boot 或仅有统一内核镜像的系统需要另行适配。先确认固件启动菜单可以独立启动 Linux，保留这个回退入口。

## 生成 Linux.efi

在 Linux 上准备 Python 3、GRUB 的 `grub-mkimage`、`grub-script-check`、`grub-file` 以及同版本 `x86_64-efi` 模块。也支持 `grub2-` 前缀的工具。用以下命令确认 Linux EFI 系统分区的挂载点和 FAT **UUID**。不要填写 PARTUUID、磁盘编号或 Linux 根文件系统的 UUID。

```sh
lsblk -o NAME,FSTYPE,UUID,PARTUUID,MOUNTPOINTS
```

在仓库根目录运行下列命令，把 `XXXX-XXXX` 换为自己的 FAT UUID。多个分区 UUID 相同时，GRUB 会使用首个匹配项，请先消除歧义。

```sh
python3 linux/build-linux.py XXXX-XXXX
```

脚本检查配置语法和镜像架构，只在当前目录生成 `Linux.efi`，遇到同名文件会停止。它不会修改磁盘分区、已有 GRUB、固件启动顺序或 OpenCore 配置。UUID 会嵌进镜像，请把生成文件留在本地。原理见 [GNU GRUB 手册](https://www.gnu.org/software/grub/manual/grub/grub.pdf#page=43)。

## 加入自己的 EFI

首次生成时运行

```sh
python3 build.py --new --linux Linux.efi
```

已有自己的机型标识时，沿用私有配置

```sh
python3 build.py --reuse old.plist --linux Linux.efi --profile Daily
```

根目录构建器会添加 `Misc → Tools` 项并复制工具。保留名称 `Linux` 和路径 `Linux.efi`，以便 [定制菜单](../picker/README.md) 识别。之后重新构建时省略 `--linux` 就能移除该项。

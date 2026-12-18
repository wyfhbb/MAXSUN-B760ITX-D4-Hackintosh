"""Create a GRUB x86_64-efi bridge for a user-specified FAT filesystem UUID."""

import argparse
from hashlib import sha256
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

CONFIG = """\
search --no-floppy --fs-uuid --set=nixos_esp @UUID@
if [ -n "$nixos_esp" ]; then
    set root=$nixos_esp
    if [ -f /EFI/NixOS-boot/grubx64.efi ]; then
        chainloader /EFI/NixOS-boot/grubx64.efi
        boot
    fi
    if [ -f /grub/grub.cfg ]; then
        set prefix=($root)/grub
        configfile /grub/grub.cfg
    fi
fi
echo "Cannot start Linux. Try the firmware boot menu."
sleep 8
exit
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("uuid", help="FAT filesystem UUID of the Linux ESP (XXXX-XXXX)")
    args = parser.parse_args()
    if not re.fullmatch(r"[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}", args.uuid):
        parser.error("Expected the FAT filesystem UUID (XXXX-XXXX), not a PARTUUID or a device path")
    output = Path.cwd() / "Linux.efi"
    if output.exists():
        parser.error("Linux.efi already exists in the working directory")
    for prefix in ("grub-", "grub2-"):
        if all(shutil.which(prefix + tool) for tool in ("script-check", "mkimage", "file")):
            break
    else:
        parser.error("Install GRUB tools and x86_64-efi modules first")
    with TemporaryDirectory(prefix=".linux-", dir=Path.cwd()) as tmp:
        cfg = Path(tmp) / "bridge.cfg"
        image = Path(tmp) / "Linux.efi"
        cfg.write_text(CONFIG.replace("@UUID@", args.uuid.upper()), encoding="ascii")
        subprocess.run([prefix + "script-check", cfg], check=True)
        subprocess.run([
            prefix + "mkimage", "-O", "x86_64-efi", "-o", image, "-p", "/grub", "-c", cfg,
            "part_gpt", "fat", "normal", "search", "search_fs_uuid", "test", "chain",
            "configfile", "echo", "boot", "sleep",
        ], check=True)
        subprocess.run([prefix + "file", "--is-x86_64-efi", image], check=True)
        data = image.read_bytes()
        with output.open("xb") as out:
            out.write(data)
        print(f"{sha256(data).hexdigest()}  {output.name}")


if __name__ == "__main__":
    main()

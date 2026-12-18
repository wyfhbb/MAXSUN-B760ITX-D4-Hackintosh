"""Check the public template and optionally a local build, without printing any identity."""
from pathlib import Path
import argparse
import hashlib
import json
import plistlib
import re


root = Path(__file__).resolve().parents[1]
fields = ('SystemSerialNumber', 'MLB', 'SystemUUID', 'ROM')
empty = ('', '', '', b'')


def check(ok, why):
    if not ok:
        raise SystemExit(why)


def config(path):
    c = plistlib.loads(path.read_bytes())
    g = c['PlatformInfo']['Generic']
    check(g['SystemProductName'] == 'MacPro7,1', 'Wrong SMBIOS model')
    check(c['Misc']['Boot']['Timeout'] == 30, 'Check timeout')
    check(c['Booter']['Quirks']['EnableWriteUnprotector'], 'Check the tested firmware workaround')
    return c, tuple(g[k] for k in fields)


def usb(oc):
    info = plistlib.loads((oc/'Kexts/USBMap.kext/Contents/Info.plist').read_bytes())
    ports = info['IOKitPersonalities']['MacPro7,1-XHCI']['IOProviderMergeProperties']['ports']
    check({k: v['UsbConnector'] for k, v in ports.items()} ==
          {'HS01': 9, 'SS01': 9, 'HS02': 255, 'SS02': 255, 'HS05': 0, 'HS06': 0,
           'HS07': 0, 'HS08': 0, 'HS14': 255}, 'Unexpected rear USB map')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dist', nargs='?', type=Path)
    args = parser.parse_args()
    source = root/'EFI/OC'
    cfg, values = config(source/'config.plist')
    check(values == empty, 'Public template contains identity data!')
    check([t['Path'] for t in cfg['Misc']['Tools']] == ['Memtest86Plus.efi'], 'Private boot path in public configuration')
    check(not list(source.rglob('Linux.efi')), 'Do not distribute a local GRUB bridge')
    usb(source)
    lock = json.loads((root/'sources.lock.json').read_text(encoding='utf8'))
    check(len(lock) == 17, 'Incomplete lockfile')
    for item in lock.values():
        check(re.fullmatch(r'[0-9a-f]{64}', item['sha256']), 'Invalid digest')
        check(item['url'].startswith('https://'), 'HTTPS required')
    print('Public template, USB map and source manifest OK')
    if args.dist is None:
        return
    d = args.dist
    oc = d/'EFI/OC'
    usb(oc)
    active, identity = config(oc/'config.plist')
    check((identity == empty and (d/'NOT-READY.txt').is_file()) or
          (all(identity) and not (d/'NOT-READY.txt').exists()), 'Inconsistent identity state')
    check((oc/'Tools/Linux.efi').is_file() == any(t['Path'] == 'Linux.efi' and t['Enabled']
          for t in active['Misc']['Tools']), 'Check Linux bridge')
    files = [oc/'OpenCore.efi', d/'EFI/BOOT/BOOTX64.EFI', oc/'Drivers/OpenRuntime.efi',
             oc/'Drivers/OpenCanopy.efi', oc/'Drivers/HfsPlus.efi']
    for f in files:
        check(f.read_bytes()[:2] == b'MZ', 'Unexpected UEFI binary')
    data = (oc/'Kexts/CPUFriendAlt.kext/Contents/Info.plist').read_bytes()
    check(hashlib.sha256(data).hexdigest() ==
          '6e4205158c6404662ee31d2c6528180eca934f11cda0ec72dd90461e15961025', 'Unexpected CPU provider')
    selected = []
    for mode in ('Daily', 'Install', 'Update', 'Wired', 'Rescue'):
        profile, other = config(d/'Profiles'/(mode+'.plist'))
        check(other == identity, 'Profile identity mismatch')
        if active == profile:
            selected.append(mode)
        enabled = {k['BundlePath'] for k in profile['Kernel']['Add'] if k['Enabled']}
        check(('ForbiddenItlwm.kext' in enabled) == (mode in ('Install', 'Daily', 'Update')), 'Check Wi-Fi profile')
        check(('BlueToolFixup.kext' in enabled) == (mode in ('Install', 'Daily')), 'Check Bluetooth profile')
        check(('CPUFriendAlt.kext' in enabled) == (mode != 'Rescue'), 'Check CPU profile')
    check(len(selected) == 1, 'Active config must match one complete profile')
    print('Built EFI and five profiles OK. Selected', selected[0])


if __name__ == '__main__':
    main()

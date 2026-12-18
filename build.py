#!/usr/bin/env python3
"""Build an EFI for the MS-Terminator B760ITX D4. No disk/firmware operations."""
import argparse
import base64
import concurrent.futures
import copy
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import plistlib
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
import uuid
import zipfile

ROOT = Path(__file__).resolve().parent
MODEL = 'MacPro7,1'
APPLE = '7C436110-AB2A-4BBB-A880-FE41995C9F82'
OC = '4D1FDA02-38C7-4A6A-9CC6-4BCCA8B30102'
OC_ZIP = 'OpenCore-1.0.8-RELEASE.zip'
THEME_ZIP = 'UM480XT-release.zip'
PROFILES = ('Install', 'Daily', 'Update', 'Wired', 'Rescue')
FIELDS = ('SystemSerialNumber', 'MLB', 'SystemUUID', 'ROM')
EMPTY = dict(SystemSerialNumber='', MLB='', SystemUUID='', ROM=b'')
sha = lambda data: hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def obtain(cache, name, record, offline):
    require(name == Path(name).name and name.endswith('.zip'), 'Invalid ZIP name')
    dest = cache / name
    expected = record['sha256']
    if dest.is_file():
        require(sha(dest.read_bytes()) == expected, f'Checksum mismatch in {name}. Move it out of cache and retry.')
        return
    require(not offline, f'Not cached: {name}')
    url = record['url']
    require(url.startswith('https://'), 'HTTPS required')
    print('Downloading', name, flush=True)
    for attempt in range(3):
        try:
            with tempfile.TemporaryDirectory(dir=cache) as temp:
                p = Path(temp) / 'part'
                request = urllib.request.Request(url, headers={'User-Agent': 'B760ITX-OpenCore-Builder/1.0'})
                with urllib.request.urlopen(request, timeout=65) as src, p.open('wb') as out:
                    require(src.geturl().startswith('https://'), 'Insecure redirect')
                    shutil.copyfileobj(src, out)
                require(sha(p.read_bytes()) == expected, 'SHA-256 mismatch')
                p.replace(dest)
                return
        except (OSError, ValueError) as exc:
            if attempt == 2:
                raise RuntimeError(f'{name}: {exc}. See sources.lock.json for manual download.') from exc
            time.sleep(2 ** attempt)


def patch_blob(xml, old, new):
    """Keep byte-for-byte formatting of both nested XML plists."""
    hits = [m for m in re.finditer(rb'<data>([A-Za-z0-9+/=\s]+)</data>', xml)
            if base64.b64decode(m[1]) == old]
    require(len(hits) == 1 and len(old) == len(new), 'Unexpected base64 layout')
    m = hits[0]
    it = iter(base64.b64encode(new))
    field = bytes(c if chr(c).isspace() else next(it) for c in m[1])
    return xml[:m.start(1)] + field + xml[m.end(1):]


def provider(src):
    # Only for the RKL attachment pinned in sources.lock.json. Do not reuse these
    # offsets on other profiles. The two QoS ceilings refer to zero-based slots.
    require(sha(src) == '4b8788ecab7671170d9e33854dbfd4ea733b9c056711799fd11637703f2b7ac8', 'Wrong provider')
    inner = plistlib.loads(src)['IOKitPersonalities']['CPUFriendDataProvider']['cf-frequency-data']
    vector, = plistlib.loads(inner)['IOPlatformPowerProfile']['FrequencyVectors']
    require(sha(vector) == '4ae124967476b211482ebb7e558c40709093b82a2026dffd94249c2f5fc9d603', 'Unknown vector')
    v = bytearray(vector)
    for offset, key in ((5864, b'REALTIME_SHORT'), (5947, b'KERNEL')):
        require(v[offset-17:offset-1].rstrip(b'\0') == key and v[offset] == 6, 'Unexpected QoS record')
        v[offset] = 4
    require(v[7164:7167] == b'hwp' and v[7184:7187] == b'on\0', 'Missing hwp setting')
    v[7184:7187] = b'off'
    result = patch_blob(src, inner, patch_blob(inner, vector, v))
    require(sha(result) == '6e4205158c6404662ee31d2c6528180eca934f11cda0ec72dd90461e15961025', 'CPU profile verification failed')
    return result


def put(root, name, content):
    rel = PurePosixPath(name)
    require(not rel.is_absolute() and '..' not in rel.parts and '\\' not in name and ':' not in name, 'Unsafe path')
    path = root.joinpath(*rel.parts)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(content)


def unpack(root, opts, lock):
    for name, item in lock.items():
        archive = (opts.cache / name).read_bytes()
        require(sha(archive) == item['sha256'], f'Archive changed: {name}')
        with zipfile.ZipFile(io.BytesIO(archive)) as z:
            for path, member in item['files'].items():
                require(path.startswith('EFI/'), 'Invalid target path')
                put(root, path, z.read(member))
            if name == 'rkl.zip':
                info = z.read('CPUFriendDataProvider.kext/Contents/Info.plist')
                put(root, 'EFI/OC/Kexts/CPUFriendAlt.kext/Contents/Info.plist', provider(info))
            if name == OC_ZIP:
                for tool in ('ocvalidate', 'macserial'):
                    suffix = {'win32': '.exe', 'darwin': '', 'linux': '.linux'}[sys.platform]
                    exe = tool + suffix
                    put(root, 'Utilities/' + exe, z.read(f'Utilities/{tool}/{exe}'))
                    (root / 'Utilities' / exe).chmod(0o755)
                if opts.stock:
                    put(root, 'EFI/OC/Drivers/OpenCanopy.efi', z.read('X64/EFI/OC/Drivers/OpenCanopy.efi'))
    for name in ['ACPI/SSDT-AWAC.aml', 'ACPI/SSDT-EC-USBX.aml', 'ACPI/SSDT-PLUG-ALT.aml',
                 'Kexts/USBMap.kext/Contents/Info.plist', 'Drivers/OpenCanopy.efi']:
        if name == 'Drivers/OpenCanopy.efi' and opts.stock:
            continue
        f = 'EFI/OC/' + name
        put(root, f, (ROOT / f).read_bytes())
    if opts.linux:
        data = opts.linux.read_bytes()
        pe = int.from_bytes(data[60:64], 'little')
        require(data[:2] == b'MZ' and data[pe:pe+6] == b'PE\0\0\x64\x86'
                and data[pe+92:pe+94] == b'\x0a\x00', 'Expected an x86_64 EFI application')
        put(root, 'EFI/OC/Tools/Linux.efi', data)


def read_rom(value):
    value = re.sub(r'[:-]', '', value.strip())
    require(re.fullmatch('[0-9a-fA-F]{12}', value), 'ROM must be six hex bytes, e.g. the wired LAN MAC.')
    mac = bytes.fromhex(value)
    require(mac != bytes(6) and not (mac[0] & 1), 'Invalid ROM. Use a unicast Ethernet address.')
    return mac


def identity(opts, serial):
    if opts.template:
        return EMPTY
    if opts.reuse:
        old = plistlib.loads(opts.reuse.read_bytes())['PlatformInfo']['Generic']
        require(old['SystemProductName'] == MODEL, 'Only MacPro7,1 identities can be reused.')
        ids = {key: old[key] for key in FIELDS}
    else:
        mac = read_rom(input('请输入本机有线网卡 MAC 地址作为 ROM（12 位十六进制）> '))
        pairs = subprocess.check_output([serial, '-m', MODEL, '-n', '50'], text=True).splitlines()
        candidates = [line for line in pairs if '|' in line]
        require(candidates, 'macserial returned no MacPro7,1 identities')
        pair = secrets.choice(candidates)
        sn, mlb = [v.strip() for v in pair.strip().split('|')]
        ids = dict(SystemSerialNumber=sn, MLB=mlb, SystemUUID=str(uuid.uuid4()).upper(), ROM=mac)
    require(re.fullmatch('[A-Z0-9]{12}', ids['SystemSerialNumber'])
            and re.fullmatch('[A-Z0-9]{17}', ids['MLB']), 'Invalid serial / MLB format')
    require(uuid.UUID(ids['SystemUUID']).int != 0, 'Invalid SystemUUID')
    require(isinstance(ids['ROM'], bytes) and read_rom(ids['ROM'].hex()) == ids['ROM'], 'Invalid ROM')
    return ids


def profile(base, ids, mode, opts):
    cfg = copy.deepcopy(base)
    cfg['PlatformInfo']['Generic'].update(ids)
    if opts.goldengate:
        cfg['Misc']['Boot']['PickerVariant'] = 'Acidanthera\\GoldenGate'
    if opts.linux:
        tool = cfg['Misc']['Tools'][0].copy()
        tool.update(Name='Linux', Path='Linux.efi', Comment='Local GRUB bridge',
                    Auxiliary=False, Flavour='Linux', RealPath=True, Enabled=True)
        cfg['Misc']['Tools'].insert(0, tool)
    nv = cfg['NVRAM']
    a = nv['Add'][APPLE]
    debug = '-v keepsyms=1 debug=0x100'
    if mode != 'Daily':
        cfg['Misc']['Debug'].update(AppleDebug=True, ApplePanic=True, Target=67)
        a['boot-args'] = debug + ' ' + a['boot-args']
    disabled = set()
    if mode in ('Update', 'Wired', 'Rescue'):
        disabled.update(('BlueToolFixup', 'IntelBluetoothFirmware', 'BTLEAdvFixup'))
        a['boot-args'] = a['boot-args'].removesuffix(' -btleadv')
        for name in ('bluetoothInternalControllerInfo', 'bluetoothExternalDongleFailed'):
            a.pop(name)
            nv['Delete'][APPLE].remove(name)
    if mode in ('Wired', 'Rescue'):
        disabled.add('ForbiddenItlwm')
    if mode == 'Rescue':
        disabled.update(('WhateverGreen', 'SimpleHDA', 'CPUFriend', 'CPUFriendAlt', 'SMCProcessor',
                         'NVMeFix', 'RestrictEvents'))
        a['boot-args'] = debug
        nv['Add'][OC].pop('revcpuname')
        nv['Delete'][OC].remove('revcpuname')
        cfg['Kernel']['Patch'] = [dict(Arch='x86_64', Base='', Comment='Navi 14 AGDP fallback without WhateverGreen',
            Count=1, Enabled=True, Find=b'board-id\0', Identifier='com.apple.driver.AppleGraphicsDevicePolicy',
            Limit=0, Mask=b'', MaxKernel='25.99.99', MinKernel='25.0.0', Replace=b'board-ix\0', ReplaceMask=b'', Skip=0)]
    for k in cfg['Kernel']['Add']:
        if k['BundlePath'].removesuffix('.kext') in disabled:
            k['Enabled'] = False
    return cfg


def verify(root, cfg, path):
    oc = root / 'EFI' / 'OC'
    paths = [root/'EFI/BOOT/BOOTX64.EFI', oc/'OpenCore.efi']
    for group, entries in (('Drivers', cfg['UEFI']['Drivers']), ('ACPI', cfg['ACPI']['Add']),
                           ('Tools', cfg['Misc']['Tools'])):
        paths.extend(oc/group/e['Path'] for e in entries if e['Enabled'])
    for k in cfg['Kernel']['Add']:
        if k['Enabled']:
            paths.extend(oc/'Kexts'/k['BundlePath']/k[key] for key in ('PlistPath', 'ExecutablePath') if k[key])
    for p in paths:
        require(p.is_file() and p.stat().st_size, f'Missing file: {p.name}')
    if cfg['Misc']['Boot']['PickerVariant'] == 'windows11':
        require((oc/'Resources/Image/windows11/Background.icns').is_file(), 'Missing background')
    validator, = (root / 'Utilities').glob('ocvalidate*')
    result = subprocess.run([validator, path], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if result.returncode:
        # A failing tool may include a private field. Never print the raw plist.
        raise ValueError('ocvalidate rejected ' + path.name + '. Check the configuration locally.')
    print(f'{path.name}   ocvalidate OK')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    auth = parser.add_mutually_exclusive_group(required=True)
    auth.add_argument('--new', action='store_true', help='Create a new MacPro7,1 identity locally')
    auth.add_argument('--reuse', type=Path, metavar='CONFIG', help='Reuse your own previous MacPro7,1 identity')
    auth.add_argument('--template', action='store_true', help='For inspection only, no SMBIOS identity')
    parser.add_argument('--profile', choices=PROFILES, default='Install')
    parser.add_argument('--linux', type=Path, metavar='Linux.efi', help='Add your own NixOS GRUB bridge')
    parser.add_argument('--stock', action='store_true', help='Use stock OpenCanopy without the custom memory feature')
    parser.add_argument('--goldengate', action='store_true', help='Use GoldenGate instead of downloading the UM480XT theme')
    parser.add_argument('--offline', action='store_true', help='Require local archives in the cache')
    parser.add_argument('--cache', type=Path, default=ROOT / '.cache')
    parser.add_argument('--output', type=Path, default=ROOT / 'dist', help='New directory only')
    opts = parser.parse_args()
    require(sys.version_info >= (3, 9) and sys.platform in ('linux', 'darwin', 'win32'), 'Requires Python 3.9+ on Windows, Linux or macOS')
    out = opts.output.absolute()
    require(not out.exists() and not out.is_symlink(), 'Output already exists. Use --output with a new folder.')
    base = plistlib.loads((ROOT/'EFI/OC/config.plist').read_bytes())
    generic = base['PlatformInfo']['Generic']
    require(generic['SystemProductName'] == MODEL and all(generic[k] == EMPTY[k] for k in FIELDS),
            'Use the blank source template. For a previous identity use --reuse, never edit the public template.')
    lock = json.loads((ROOT/'sources.lock.json').read_text('utf-8'))
    if opts.goldengate:
        lock.pop(THEME_ZIP)
    opts.cache.mkdir(exist_ok=True, parents=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        jobs = [pool.submit(obtain, opts.cache, name, item, opts.offline) for name, item in lock.items()]
        for job in jobs:
            job.result()
    out.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=out.parent, prefix='.b760-') as tmp:
        root = Path(tmp) / 'result'
        unpack(root, opts, lock)
        macserial, = (root/'Utilities').glob('macserial*')
        ids = identity(opts, macserial)
        for mode in PROFILES:
            cfg = profile(base, ids, mode, opts)
            path = f'Profiles/{mode}.plist'
            put(root, path, plistlib.dumps(cfg, sort_keys=False))
            verify(root, cfg, root/path)
        put(root, 'EFI/OC/config.plist', (root/'Profiles'/(opts.profile+'.plist')).read_bytes())
        if opts.template:
            put(root, 'NOT-READY.txt', b'Blank identity. Do not boot. Run build.py --new or --reuse.\n')
        require(not out.exists(), 'Output path is now occupied')
        root.rename(out)
    print(f'Output: {out}   profile: {opts.profile}')
    print('警告：未洗三码，不要启动！' if opts.template else '已写入本机专用身份。请妥善备份，勿上传或分享生成目录。')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, RuntimeError, KeyError, EOFError, subprocess.CalledProcessError, zipfile.BadZipFile) as exc:
        sys.exit('Build stopped: ' + str(exc))

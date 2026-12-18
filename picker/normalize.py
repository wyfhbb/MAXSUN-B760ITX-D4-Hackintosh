"""Remove the local compiler path from the unsigned AUDK OpenCanopy debug record."""
from pathlib import Path
import struct
import sys


def normalize(data):
    pe, = struct.unpack_from('<I', data, 60)
    count, = struct.unpack_from('<H', data, pe+6)
    size, = struct.unpack_from('<H', data, pe+20)
    opt = pe + 24
    if (data[pe:pe+6] != b'PE\0\0\x64\x86' or size != 240 or
            data[opt+64:opt+68] != bytes(4) or data[opt+144:opt+152] != bytes(8)):
        raise ValueError('Expected an unsigned, checksum-free AUDK x64 driver')
    sections = [opt + size + i * 40 for i in range(count)]
    debug, = [s for s in sections if data[s:s+8] == b'.debug\0\0']
    rva, length, start = struct.unpack_from('<III', data, debug+12)
    if (rva, 28) != struct.unpack_from('<II', data, opt+160):
        raise ValueError('Unknown debug directory layout')
    kind, record_length, _, raw = struct.unpack_from('<IIII', data, start+12)
    if (kind != 2 or raw < start+28 or raw+record_length > start+length or
            data[raw:raw+4] != b'NB10'):
        raise ValueError('Expected CodeView NB10 in .debug')
    a, b = raw+16, raw+record_length
    name = b'OpenCanopy.dll'
    if not data[a:b].split(b'\0')[0].endswith(name):
        raise ValueError('Wrong module')
    return data[:a] + name.ljust(b-a, b'\0') + data[b:]


if __name__ == '__main__':
    source, target = map(Path, sys.argv[1:])
    normalized = normalize(source.read_bytes())
    with target.open('xb') as out:
        out.write(normalized)

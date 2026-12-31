"""Takes the partitions out of an Android system image.

Google's emulator images keep the system, and Google's own apps, in a "super"
partition: several partitions packed into one, with a table of where each piece
is. This reads that table and writes each partition to a file of its own.

  python3 super.py system.img /where/to/put/them

The layout is Android's, from liblp/metadata_format.h in its system/core.
"""

from __future__ import annotations

import pathlib
import struct
import sys
from typing import BinaryIO

SECTOR = 512
RESERVED = 4096  # nothing is kept in a super partition's first bytes
GEOMETRY_SIZE = 4096  # and there are two copies of it
GEOMETRY_MAGIC = 0x616C4467
HEADER_MAGIC = 0x414C5030
TABLES_AT = 80  # where the header says where its tables are
COPY = 1 << 22


def _read(image: BinaryIO, at: int, size: int) -> bytes:
    image.seek(at)
    data = image.read(size)
    if len(data) != size:
        raise ValueError('the image ends too soon')
    return data


def find_super(image: BinaryIO) -> int:
    """Finds where the super partition starts, in bytes.

    Returns:
        Its place in the disk image, or 0 if the image isn't a whole disk and
        so should be a super partition itself.
    """
    header = _read(image, SECTOR, 92)
    if header[:8] != b'EFI PART':
        return 0
    table, count, size = struct.unpack_from('<QII', header, 72)
    for i in range(count):
        entry = _read(image, table * SECTOR + i * size, size)
        name = entry[56:128].decode('utf-16le').rstrip('\0')
        if name == 'super':
            return struct.unpack_from('<Q', entry, 32)[0] * SECTOR
    raise ValueError('the image has no super partition')


def extract(image: BinaryIO, folder: pathlib.Path) -> list[str]:
    """Writes each partition that holds something to <folder>/<name>.img."""
    start = find_super(image)
    magic, = struct.unpack('<I', _read(image, start + RESERVED, 4))
    if magic != GEOMETRY_MAGIC:
        raise ValueError('the super partition has an unknown layout')
    at = start + RESERVED + 2 * GEOMETRY_SIZE
    header = _read(image, at, 256)
    if struct.unpack_from('<I', header)[0] != HEADER_MAGIC:
        raise ValueError('the super partition has an unknown layout')
    at += struct.unpack_from('<I', header, 8)[0]

    def table(number: int) -> list[bytes]:
        offset, count, size = struct.unpack_from(
            '<III', header, TABLES_AT + 12 * number)
        return [_read(image, at + offset + i * size, size)
                for i in range(count)]

    names, pieces = [], table(1)
    for partition in table(0):
        name = partition[:36].rstrip(b'\0').decode('ascii')
        first, count = struct.unpack_from('<II', partition, 40)
        if not count:
            continue
        if not name.replace('_', '').isalnum():
            raise ValueError('a partition has a strange name')
        with open(folder / f'{name}.img', 'wb') as out:
            for piece in pieces[first:first + count]:
                sectors, kind, where, _ = struct.unpack_from('<QIQI', piece)
                left = sectors * SECTOR
                if kind:  # only zeros
                    out.truncate(out.tell() + left)
                    out.seek(left, 1)
                    continue
                image.seek(start + where * SECTOR)
                while left:
                    data = image.read(min(left, COPY))
                    if not data:
                        raise ValueError('the image ends too soon')
                    out.write(data)
                    left -= len(data)
        names.append(name)
    return names


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        with open(sys.argv[1], 'rb') as image:
            print(' '.join(extract(image, pathlib.Path(sys.argv[2]))))
    except (OSError, ValueError, struct.error) as error:
        print(f'It could not be taken apart: {error}.', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())

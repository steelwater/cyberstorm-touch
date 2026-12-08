"""Verified movement fields in scenario SxPy.DAT resources, not map artwork."""

from dataclasses import dataclass
import struct

from .compression import unwrap


@dataclass(frozen=True)
class TerrainMovementData:
    terrain_bytes: tuple[int, ...]
    overlay_bytes: tuple[int, ...]
    height_percent: int


def decode_terrain_movement(data):
    data = unwrap(data, limit=1221)
    if len(data) < 0x6f + 39 * 14 + 1:
        raise ValueError('truncated scenario terrain movement records')
    if struct.unpack_from('<I', data)[0] != 0xabbaabba:
        raise ValueError('unsupported scenario DAT signature')
    # The original loader clears its destination before reading short resources.
    data = data.ljust(1221, b'\0')
    return TerrainMovementData(
        tuple(data[0x6f + 39 * i] for i in range(15)),
        (0,) + tuple(data[0x2b7 + 8 * i] for i in range(1, 65)),
        data[0x12],
    )

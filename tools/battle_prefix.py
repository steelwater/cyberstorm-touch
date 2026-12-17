"""Inspect the traced GOG 1.1 battle prefix only. Never follow saved pointers."""

from dataclasses import dataclass
import struct


@dataclass(frozen=True)
class BattlePrefix:
    map_offset: int
    mission_offset: int
    world_index: int
    system: int
    planet: int
    timing_input: int
    file_index: int

    def cell_offset(self, x, y):
        """Byte offset in the first array for an in-mask doubled coordinate."""
        dx, dy = abs(x - 31), abs(y - 63)
        if (x & 1) != (y & 1) or max(dx, (dx + dy) // 2) > 31:
            raise ValueError('outside the doubled battle grid')
        slot = 1 + x + 64 * (y >> 1)
        return self.map_offset + 64 + 12 * slot


def inspect_battle_prefix(data):
    """Locate the map and mission in an active battle. Later sections are unchecked."""
    position = 0

    def take(size):
        nonlocal position
        start = position
        if size > len(data) - start:
            raise ValueError('truncated battle prefix')
        position += size
        return start

    def count(limit):
        value, = struct.unpack_from('<I', data, take(4))
        if value > limit:
            raise ValueError('battle record count exceeds capacity')
        return value

    header = take(60)
    magic, version, mode, kind = struct.unpack_from('<4sIII', data, header)
    if (magic, version, mode) != (b'CYB:', 0xeb88, 1) or kind not in (2, 3):
        raise ValueError('unsupported active battle header')
    take(0x74f3)
    # The serialized battle object starts at runtime offset 0x10.
    battle = take(0x111d)
    world, = struct.unpack_from('<I', data, battle + 0x2d6 - 0x10)
    extra, = struct.unpack_from('<I', data, battle + 0x10f1 - 0x10)

    for _ in range(count(400)):
        record = take(0x98)
        tag, = struct.unpack_from('<i', data, record + 0x10)
        attached, = struct.unpack_from('<I', data, record + 0x52)
        if tag <= -9999:
            take(0x10b + 0x7e)
        elif tag == 0:
            take(0x10b)
        if attached:
            take(0x494)
    take(111 * count(249))
    take(67 * count(499))

    map_offset = take(64)
    # Radius, span, doubled center, center slot, shift, stride, padding, count.
    geometry = struct.unpack_from('<9I', data, map_offset + 8)
    if geometry != (31, 63, 31, 63, 2016, 6, 64, 1, 4032):
        raise ValueError('unsupported battle map geometry')
    take(4033 * 12)
    take(4033 * 8)

    # Each companion block holds a count and two count-plus-one byte arrays.
    for _ in range(10 if extra else 1):
        if count(4032) != 4032:
            raise ValueError('battle companion count differs from map')
        take(2 * 4033)
    if extra:
        take(0x120 + 3 * 4)

    mission = take(0xa8)
    system, planet = struct.unpack_from('<II', data, mission + 4)
    timing, = struct.unpack_from('<I', data, mission + 0x18)
    file_index, = struct.unpack_from('<I', data, mission + 0x38)
    return BattlePrefix(map_offset, mission, world, system, planet, timing, file_index)


@dataclass(frozen=True)
class SlotComparison:
    selection: int
    differing_offsets: tuple[int, ...] | None


def compare_selected_slot(data):
    """Compare the saved slot with its mission copy, without inferring provenance."""
    prefix = inspect_battle_prefix(data)
    state = 60
    selection, = struct.unpack_from('<h', data, state + 0x410)
    # The normal selector accepts 0–8. Quick start writes 9 directly.
    if not 0 <= selection <= 9:
        return SlotComparison(selection, None)
    slot = state + 8 + selection * 0x58
    copy = prefix.mission_offset + 4
    differences = tuple(i for i in range(0x58) if data[slot + i] != data[copy + i])
    return SlotComparison(selection, differences)

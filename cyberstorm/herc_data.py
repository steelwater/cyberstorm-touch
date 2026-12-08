"""Read verified HERC/pilot fields from the supported GOG 1.1 executable.

The executable is data only: it is never imported or executed. Addresses and
field meanings are documented in docs/research/milestone-4.md. These initial
values do not substitute for effective runtime stats or movement legality.
"""

from dataclasses import dataclass
import hashlib
from pathlib import Path
import struct


EXECUTABLE_SIZE = 736256
EXECUTABLE_SHA256 = 'b9d950fe3682885943ae1e7fe1b68a1b1e7b9b0c6d44fa426459eb879965b181'
_DATA_ADDRESS = 0x48a000
_DATA_OFFSET = 0x88a00
_DATA_SIZE = 0x1d000
_REGISTRY = 0x493d90
_PILOT_POINTERS = 0x493cd8


@dataclass(frozen=True)
class ChassisDefinition:
    index: int
    text_id: int
    weight: int
    rotation_cost: int
    ascent_bases: tuple[int, ...]
    descent_bases: tuple[int, ...]


@dataclass(frozen=True)
class DriveDefinition:
    index: int
    text_id: int
    weight: int
    energy_factor: int


@dataclass(frozen=True)
class EnergyDefinition:
    index: int
    text_id: int
    weight: int
    capacity: int


@dataclass(frozen=True)
class PilotDefinition:
    index: int
    name: str
    initial_piloting: int
    maximum_piloting: int


@dataclass(frozen=True)
class HercDefinitions:
    """Definition indices retain original stubs; no roster/loadout is invented."""

    chassis: tuple[ChassisDefinition, ...]
    drives: tuple[DriveDefinition, ...]
    reactors: tuple[EnergyDefinition, ...]
    batteries: tuple[EnergyDefinition, ...]
    pilots: tuple[PilotDefinition, ...]


def load_herc_definitions(root):
    """Read definitions without changing the renderer's archive-only contract."""
    path = Path(root) / 'CSTORM.EXE'
    if not path.is_file() or path.is_symlink():
        raise ValueError('missing or unsupported executable: CSTORM.EXE')
    with path.open('rb') as source:
        data = source.read(EXECUTABLE_SIZE + 1)
    if len(data) != EXECUTABLE_SIZE:
        raise ValueError('unsupported GOG 1.1 executable size: CSTORM.EXE')
    if hashlib.sha256(data).hexdigest() != EXECUTABLE_SHA256:
        raise ValueError('unsupported GOG 1.1 executable checksum: CSTORM.EXE')
    return _decode_definitions(data[_DATA_OFFSET:_DATA_OFFSET + _DATA_SIZE])


def _decode_definitions(section):
    """Decode a DGROUP section; generated fixtures exercise this boundary."""
    def read(address, size):
        offset = address - _DATA_ADDRESS
        if offset < 0 or size < 0 or offset + size > len(section):
            raise ValueError('definition reference is outside executable data section')
        return section[offset:offset + size]

    def records(slot, minimum_stride):
        _, address, stride, text_id, count = struct.unpack(
            '<5I', read(_REGISTRY + slot * 20, 20))
        if not 1 <= count <= 256 or stride < minimum_stride:
            raise ValueError('invalid definition registry count or stride')
        payload = read(address, stride * count)
        return [(i, text_id + i, payload[i * stride:(i + 1) * stride])
                for i in range(count)]

    chassis = tuple(ChassisDefinition(
        i, label, struct.unpack_from('<i', record, 0x17)[0],
        struct.unpack_from('<i', record, 0x27d)[0],
        struct.unpack_from('<7i', record, 0x28d),
        struct.unpack_from('<7i', record, 0x2ad))
        for i, label, record in records(0, 0x2c9))
    drives = tuple(DriveDefinition(i, label, *struct.unpack_from('<2i', record, 0x17))
                   for i, label, record in records(2, 0x1f))

    def energy(slot):
        return tuple(EnergyDefinition(i, label, *struct.unpack_from('<2i', record, 0x17))
                     for i, label, record in records(slot, 0x1f))

    pilots = []
    for i, address in enumerate(struct.unpack('<30I', read(_PILOT_POINTERS, 120))):
        record = read(address, 0x31)
        name = record[1:13]
        if record[0] != i or b'\0' not in name:
            raise ValueError('invalid pilot identifier or unterminated name')
        try:
            name = name.split(b'\0', 1)[0].decode('ascii')
        except UnicodeDecodeError as error:
            raise ValueError('invalid pilot name encoding') from error
        initial, maximum = record[0x2f:0x31]
        if not initial <= maximum <= 99:
            raise ValueError('invalid pilot skill bounds')
        pilots.append(PilotDefinition(i, name, initial, maximum))
    return HercDefinitions(chassis, drives, energy(5), energy(6), tuple(pilots))

"""Bind explicit simulation terrain records to battlefield coordinates."""

from dataclasses import dataclass
from types import MappingProxyType
from typing import Iterable, Mapping

from .hexmap import Hex


@dataclass(frozen=True)
class TerrainCell:
    terrain: int
    overlay: int
    elevation: int

    def __post_init__(self):
        for value, limit in ((self.terrain, 15), (self.overlay, 65),
                             (self.elevation, 256)):
            if type(value) is not int or not 0 <= value < limit:
                raise ValueError('terrain, overlay or elevation index out of range')


def bind_terrain(cells: Iterable[Hex],
                 records: Iterable[tuple[Hex, TerrainCell]]) -> Mapping[Hex, TerrainCell]:
    """Require one explicit terrain record per hex, independent of record order."""
    expected = frozenset(cells)
    bound = {}
    for cell, terrain in records:
        if cell not in expected:
            raise ValueError(f'terrain record outside battlefield: {cell}')
        if cell in bound:
            raise ValueError(f'duplicate terrain record: {cell}')
        if not isinstance(terrain, TerrainCell):
            raise TypeError(f'terrain record for {cell} must be a TerrainCell')
        bound[cell] = terrain
    if missing := expected.difference(bound):
        raise ValueError(f'missing terrain record: {min(missing)}')
    return MappingProxyType(bound)

"""Recovered integer step costs; this is not yet a movement-legality engine.

Inputs must already contain effective mass, drive and pilot skill. Occupancy,
energy exceptions, facing and map-to-terrain binding remain separate unresolved
contracts; callers must not infer a legal destination from a cost alone.
"""

from dataclasses import dataclass
from typing import Mapping

from .herc_data import ChassisDefinition
from .hexmap import Hex
from .terrain_binding import TerrainCell
from .terrain_data import TerrainMovementData


@dataclass(frozen=True)
class MovementCosts:
    terrain: tuple[int, ...]
    overlays: tuple[int, ...]
    ascent: tuple[int, ...]
    descent: tuple[int, ...]

    def step(self, terrain, overlay, destination_height, source_height=None):
        """No source height represents the original no-source sentinel."""
        if not 0 <= terrain < len(self.terrain) or not 0 <= overlay < len(self.overlays):
            raise ValueError('unsupported terrain or overlay index')
        if not 0 <= destination_height <= 255:
            raise ValueError('unsupported destination elevation')
        cost = self.terrain[terrain] + self.overlays[overlay]
        if source_height is not None:
            if not 0 <= source_height <= 255:
                raise ValueError('unsupported source elevation')
            difference = destination_height - source_height
            if abs(difference) > 7:
                raise ValueError('unsupported elevation difference')
            cost += self.ascent[difference] if difference >= 0 else self.descent[-difference]
        return max(cost, 1)


def adjacent_step_cost(costs: MovementCosts, terrain: Mapping[Hex, TerrainCell],
                       source: Hex, destination: Hex) -> int:
    """Price a single geometric step between explicitly bound terrain records."""
    if source not in terrain or destination not in terrain:
        raise ValueError('step endpoints must both have terrain records')
    dx = abs(destination.column - source.column)
    # Double the row coordinate to express the half-row column stagger.
    dy = abs(2 * (destination.row - source.row)
             + destination.column % 2 - source.column % 2)
    if (dx, dy) not in ((0, 2), (1, 1)):
        raise ValueError('step endpoints must be adjacent')
    start, end = terrain[source], terrain[destination]
    return costs.step(end.terrain, end.overlay, end.elevation, start.elevation)


def build_movement_costs(scenario: TerrainMovementData, chassis: ChassisDefinition,
                         *, effective_mass: int, effective_drive: int, piloting: int):
    """Match 0x432930's positive integer arithmetic and separate height rounding."""
    if effective_mass < 100 or effective_drive < 0 or not 0 <= piloting <= 99:
        raise ValueError('invalid effective movement statistics')
    if (len(scenario.terrain_bytes) != 15 or len(scenario.overlay_bytes) != 65
            or len(chassis.ascent_bases) != 7 or len(chassis.descent_bases) != 7):
        raise ValueError('invalid movement table dimensions')
    if (any(not 0 <= v <= 255 for v in scenario.terrain_bytes + scenario.overlay_bytes)
            or not 0 <= scenario.height_percent <= 255
            or any(v < 0 for v in chassis.ascent_bases + chassis.descent_bases)):
        raise ValueError('invalid movement table values')
    weight = 100 * effective_mass // (50 + piloting)
    drive = max(10, effective_drive)

    def scale(base):
        return (base * weight + drive - 1) // drive

    terrain = tuple(scale(raw + max(3 * (raw - 16), 0))
                    for raw in scenario.terrain_bytes)
    overlays = (0,) + tuple(scale(4 * raw + 16) for raw in scenario.overlay_bytes[1:])
    height_scale = scenario.height_percent * 500 // 100

    def heights(bases):
        return (0,) + tuple(scale(base) * height_scale // 500 for base in bases)

    return MovementCosts(terrain, overlays, heights(chassis.ascent_bases),
                         heights(chassis.descent_bases))

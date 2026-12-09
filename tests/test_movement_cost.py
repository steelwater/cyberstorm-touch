"""Synthetic movement inputs prove arithmetic, not unverified game legality."""

import struct
import unittest

from cyberstorm.herc_data import ChassisDefinition
from cyberstorm.hexmap import Hex
from cyberstorm.movement_cost import MovementCosts, adjacent_step_cost, build_movement_costs
from cyberstorm.terrain_binding import TerrainCell, bind_terrain
from cyberstorm.terrain_data import TerrainMovementData, decode_terrain_movement
from test_readers import pkx


def scenario_bytes():
    data = bytearray(789)
    struct.pack_into('<I', data, 0, 0xabbaabba)
    data[0x12] = 50
    data[0x6f] = 20
    data[0x2b7 + 8] = 3
    return data


class TerrainDataTests(unittest.TestCase):
    def test_reads_raw_or_compressed_resources_and_zero_fills_missing_tail(self):
        raw = scenario_bytes()
        for data in (raw, pkx(raw)):
            result = decode_terrain_movement(data)
            self.assertEqual(result.terrain_bytes[0], 20)
            self.assertEqual(result.overlay_bytes[1], 3)
            self.assertEqual(result.overlay_bytes[-1], 0)
            self.assertEqual(result.height_percent, 50)
        self.assertEqual(len(raw), 789)

    def test_rejects_truncation_wrong_signature_and_oversized_resources(self):
        for data in (b'', scenario_bytes()[:100], bytes(789), bytes(1222)):
            with self.subTest(length=len(data)), self.assertRaises(ValueError):
                decode_terrain_movement(data)


class MovementCostTests(unittest.TestCase):
    def setUp(self):
        self.chassis = ChassisDefinition(1, 1, 100, 9, (17,) * 7, (11,) * 7)
        self.scenario = TerrainMovementData((16, 20) + (0,) * 13, (0, 3) + (0,) * 63, 50)

    def costs(self, **kwargs):
        stats = dict(effective_mass=101, effective_drive=37, piloting=49)
        stats.update(kwargs)
        return build_movement_costs(self.scenario, self.chassis, **stats)

    def test_combines_destination_terrain_overlay_and_separately_rounded_height(self):
        # W=floor(10100/99)=102; terrain bases 16 and 32; overlay base 28.
        cost = self.costs()
        self.assertEqual(cost.terrain[:2], (45, 89))
        self.assertEqual(cost.overlays[1], 78)
        # Ascending: ceil(17*102/37)=47, then floor(47*0.5)=23.
        self.assertEqual(cost.step(1, 1, 1, 0), 190)
        self.assertEqual(cost.step(1, 1, 0, 1), 182)
        self.assertEqual(cost.step(1, 1, 1), 167)

    def test_zero_source_elevation_is_not_the_absent_source_sentinel(self):
        cost = self.costs()
        self.assertEqual(cost.step(0, 0, 1, 0), 68)
        self.assertEqual(cost.step(0, 0, 1, None), 45)
        self.assertEqual(cost.step(2, 0, 0, 0), 1)
        self.assertEqual(cost.step(0, 0, 20, 20), 45)

    def test_effective_mass_drive_and_piloting_change_costs(self):
        original = self.costs().step(0, 0, 0)
        self.assertGreater(self.costs(effective_mass=202).step(0, 0, 0), original)
        self.assertLess(self.costs(effective_drive=74).step(0, 0, 0), original)
        self.assertLess(self.costs(piloting=99).step(0, 0, 0), original)
        self.assertEqual(self.costs(effective_drive=0), self.costs(effective_drive=10))

    def test_rejects_invalid_cells_without_changing_cost_tables(self):
        cost = self.costs()
        before = repr(cost)
        for args in ((-1, 0, 0), (15, 0, 0), (0, 65, 0), (0, 0, 256), (0, 0, 8, 0), (0, 0, 0, -1)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                cost.step(*args)
        self.assertEqual(repr(cost), before)

    def test_rejects_invalid_effective_statistics(self):
        for stats in (dict(effective_mass=99), dict(effective_drive=-1), dict(piloting=100)):
            with self.subTest(stats=stats), self.assertRaises(ValueError):
                self.costs(**stats)


class AdjacentStepCostTests(unittest.TestCase):
    def test_uses_destination_terrain_and_directional_elevation(self):
        low, high = Hex(0, 1), Hex(1, 0)
        terrain = bind_terrain((low, high), (
            (high, TerrainCell(1, 1, 1)), (low, TerrainCell(0, 0, 0))))
        costs = MovementCosts((3, 5), (0, 2), (0, 4), (0, 1))
        self.assertEqual(adjacent_step_cost(costs, terrain, low, high), 11)
        self.assertEqual(adjacent_step_cost(costs, terrain, high, low), 4)

    def test_rejects_missing_cells_and_nonadjacent_steps(self):
        start, distant = Hex(0, 0), Hex(1, 1)
        record = TerrainCell(0, 0, 0)
        terrain = bind_terrain((start, distant), ((start, record), (distant, record)))
        costs = MovementCosts((3,), (0,), (0,), (0,))
        for dest in (start, distant):
            with self.subTest(dest=dest), self.assertRaisesRegex(ValueError, 'adjacent'):
                adjacent_step_cost(costs, terrain, start, dest)
        with self.assertRaisesRegex(ValueError, 'both have terrain records'):
            adjacent_step_cost(costs, terrain, start, Hex(0, 1))

    def test_prices_all_six_neighbors_from_even_and_odd_columns(self):
        costs = MovementCosts((3,), (0,), (0,), (0,))
        record = TerrainCell(0, 0, 0)
        for source, neighbors in (
            (Hex(2, 2), {Hex(2, 1), Hex(2, 3), Hex(1, 1), Hex(1, 2),
                         Hex(3, 1), Hex(3, 2)}),
            (Hex(3, 2), {Hex(3, 1), Hex(3, 3), Hex(2, 2), Hex(2, 3),
                         Hex(4, 2), Hex(4, 3)}),
        ):
            cells = tuple(Hex(x, y) for x in range(1, 5) for y in range(1, 4))
            terrain = bind_terrain(cells, ((cell, record) for cell in cells))
            for destination in cells:
                with self.subTest(source=source, destination=destination):
                    if destination in neighbors:
                        self.assertEqual(adjacent_step_cost(costs, terrain, source, destination), 3)
                    else:
                        with self.assertRaisesRegex(ValueError, 'adjacent'):
                            adjacent_step_cost(costs, terrain, source, destination)

import unittest

from cyberstorm.hexmap import Hex
from cyberstorm.terrain_binding import TerrainCell, bind_terrain


class TerrainBindingTests(unittest.TestCase):
    def test_records_follow_coordinates_even_when_order_is_reversed(self):
        left, right = Hex(0, 0), Hex(1, 0)
        low, high = TerrainCell(0, 0, 0), TerrainCell(14, 64, 255)
        bound = bind_terrain((left, right), ((right, high), (left, low)))
        self.assertEqual(dict(bound), {left: low, right: high})
        with self.assertRaises(TypeError):
            bound[left] = high

    def test_rejects_missing_duplicate_and_outside_records(self):
        left, right = Hex(0, 0), Hex(1, 0)
        terrain = TerrainCell(1, 0, 2)
        for records, message in (
            ((), 'missing'),
            (((left, terrain), (left, terrain)), 'duplicate'),
            (((right, terrain),), 'outside'),
        ):
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                bind_terrain((left,), records)

    def test_rejects_indices_outside_movement_table_ranges(self):
        for values in ((15, 0, 0), (0, 65, 0), (0, 0, 256), (-1, 0, 0)):
            with self.subTest(values=values), self.assertRaises(ValueError):
                TerrainCell(*values)

    def test_rejects_a_non_terrain_value_at_a_valid_hex(self):
        cell = Hex(0, 0)
        with self.assertRaisesRegex(TypeError, 'must be a TerrainCell'):
            bind_terrain((cell,), ((cell, None),))

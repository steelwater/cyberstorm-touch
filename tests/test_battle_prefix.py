import struct
import unittest

from tools.battle_prefix import BattlePrefix, SlotComparison, compare_selected_slot, inspect_battle_prefix


def fixture(extra=False, units=()):
    data = bytearray(29999 + 4381)
    struct.pack_into('<4sIII', data, 0, b'CYB:', 0xeb88, 1, 2)
    struct.pack_into('<I', data, 29999 + 710, 12)
    struct.pack_into('<I', data, 29999 + 4321, int(extra))
    data.extend(struct.pack('<I', len(units)))
    for tag, attached, length in units:
        record = bytearray(152)
        struct.pack_into('<i', record, 16, tag)
        struct.pack_into('<I', record, 82, attached)
        data.extend(record + bytes(length))
    data.extend(struct.pack('<I', 2) + bytes(222))
    data.extend(struct.pack('<I', 1) + bytes(67))
    data.extend(struct.pack('<2I9I', 0, 1000, 31, 63, 31, 63, 2016, 6, 64, 1, 4032))
    data.extend(bytes(20 + 48396 + 32264))
    block = struct.pack('<I', 4032) + bytes(8066)
    data.extend(block)
    if extra:
        data.extend(block * 9 + bytes(300))
    mission = bytearray(168)
    struct.pack_into('<II', mission, 4, 1, 5)
    struct.pack_into('<I', mission, 24, 0xfedcba98)
    struct.pack_into('<I', mission, 56, 7)
    return data + mission


class BattlePrefixTests(unittest.TestCase):
    def test_world_timing_and_file_index_are_independent_of_later_sections(self):
        data = fixture()
        for suffix in (b'', b'opaque'):
            self.assertEqual(inspect_battle_prefix(data + suffix),
                             BattlePrefix(34681, 123475, 12, 1, 5, 0xfedcba98, 7))

    def test_optional_records_and_extra_blocks_move_the_mission_boundary(self):
        data = fixture(True, [(-9999, 0, 393), (-9998, 1, 1172), (0, 0, 267)])
        self.assertEqual(inspect_battle_prefix(data),
                         BattlePrefix(36969, 198693, 12, 1, 5, 0xfedcba98, 7))

    def test_first_array_preserves_reserved_slot_row_stride_and_parity(self):
        data = fixture()
        prefix = inspect_battle_prefix(data)
        for x, y, slot in ((31, 1, 32), (0, 62, 1985), (31, 63, 2016),
                           (32, 62, 2017), (31, 65, 2080), (31, 125, 4000)):
            with self.subTest(x=x, y=y):
                self.assertEqual(prefix.cell_offset(x, y), 34745 + 12 * slot)
        for point in ((0, 0), (31, 62), (32, 63), (-1, 63), (63, 63), (31, 127)):
            with self.subTest(point=point), self.assertRaises(ValueError):
                prefix.cell_offset(*point)

    def test_rejects_truncation_before_each_major_boundary(self):
        data = fixture(True)
        for size in (0, 59, 29998, 34379, 34680, 34744, 115404, 123474, len(data) - 1):
            with self.subTest(size=size), self.assertRaises(ValueError):
                inspect_battle_prefix(data[:size])

    def test_rejects_quickstarts_bad_geometry_and_out_of_range_counts(self):
        for offset, value in ((0, 0), (4, 0xca54), (8, 0), (12, 4), (34380, 401),
                              (34384, 250), (34610, 500), (34689, 30), (34721, 0xffffffff),
                              (115405, 4031), (123475, 4033)):
            data = fixture(True)
            struct.pack_into('<I', data, offset, value)
            with self.subTest(offset=offset), self.assertRaises(ValueError):
                inspect_battle_prefix(data)


class SlotComparisonTests(unittest.TestCase):
    def test_only_the_selected_slot_is_compared_in_both_battle_layouts(self):
        for selection, start, extra in ((0, 68, False), (8, 772, True), (9, 860, True)):
            with self.subTest(selection=selection):
                data = fixture(extra)
                struct.pack_into('<h', data, 1100, selection)
                mission = len(data) - 168
                data[start:start + 88] = data[mission + 4:mission + 92]
                data[start + 88] = 1
                data[mission + 92] = 2
                self.assertEqual(compare_selected_slot(data), SlotComparison(selection, ()))

    def test_differences_are_slot_relative_and_include_the_last_byte(self):
        data = fixture(True, [(0, 0, 267)])
        struct.pack_into('<h', data, 1100, 9)
        data[860:948] = data[-164:-76]
        for offset in (0, 4, 20, 52, 87):
            data[860 + offset] ^= 1
        self.assertEqual(compare_selected_slot(data), SlotComparison(9, (0, 4, 20, 52, 87)))

    def test_unsupported_selections_do_not_alias_other_state_or_skip_validation(self):
        data = fixture()
        for selection in (-32768, -9, -1, 10, 32767):
            struct.pack_into('<h', data, 1100, selection)
            self.assertEqual(compare_selected_slot(data), SlotComparison(selection, None))
            with self.assertRaises(ValueError):
                compare_selected_slot(data[:-1])

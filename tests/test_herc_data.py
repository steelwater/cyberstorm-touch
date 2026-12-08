"""Generated executable-section fixtures contain no original game data."""

from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch

from cyberstorm.herc_data import _decode_definitions, load_herc_definitions


def definitions_section():
    data = bytearray(0x1d000)
    base = 0x48a000
    cursor = 0x494000
    for slot, stride in ((0, 725), (2, 31), (5, 31), (6, 35)):
        struct.pack_into('<5I', data, 0x493d90 - base + slot * 20,
                         slot, cursor, stride, 1000 + slot * 10, 2)
        for index in range(2):
            offset = cursor - base + index * stride
            struct.pack_into('<2i', data, offset + 0x17, index * 123, index * 456)
            if slot == 0:
                struct.pack_into('<i', data, offset + 0x27d, 9 + index)
                struct.pack_into('<7i', data, offset + 0x28d, *range(1, 8))
                struct.pack_into('<7i', data, offset + 0x2ad, *range(11, 18))
        cursor += stride * 2
    for index in range(30):
        struct.pack_into('<I', data, 0x493cd8 - base + index * 4, cursor)
        offset = cursor - base
        data[offset] = index
        data[offset + 1:offset + 7] = b'Pilot\0'
        data[offset + 0x2f:offset + 0x31] = bytes((20 + index, 90))
        cursor += 0x40 + index  # Pointer lookup must tolerate unequal spacing.
    return data


class HercDataTests(unittest.TestCase):
    def test_preserves_definition_indices_labels_and_separate_height_costs(self):
        result = _decode_definitions(definitions_section())
        self.assertEqual([c.index for c in result.chassis], [0, 1])
        self.assertEqual(result.chassis[1].text_id, 1001)
        self.assertEqual(result.chassis[1].weight, 123)
        self.assertEqual([c.rotation_cost for c in result.chassis], [9, 10])
        self.assertEqual(result.chassis[1].ascent_bases, tuple(range(1, 8)))
        self.assertEqual(result.chassis[1].descent_bases, tuple(range(11, 18)))
        self.assertEqual(result.drives[1].energy_factor, 456)
        self.assertEqual(result.reactors[1].capacity, 456)
        self.assertEqual(result.batteries[1].text_id, 1061)

    def test_follows_pilot_pointers_without_assuming_a_fixed_stride(self):
        result = _decode_definitions(definitions_section())
        self.assertEqual(len(result.pilots), 30)
        self.assertEqual(result.pilots[29].index, 29)
        self.assertEqual(result.pilots[29].name, 'Pilot')
        self.assertEqual(result.pilots[29].initial_piloting, 49)
        self.assertEqual(result.pilots[29].maximum_piloting, 90)

    def test_rejects_truncation_invalid_registry_and_outside_pointers(self):
        cases = [definitions_section()[:100]]
        for offset, value in ((0x493d94, 0x489fff), (0x493d98, 1),
                              (0x493da0, 0), (0x493da0, 257),
                              (0x493cd8, 0x4a6fff)):
            data = definitions_section()
            struct.pack_into('<I', data, offset - 0x48a000, value)
            cases.append(data)
        for data in cases:
            with self.subTest(length=len(data)), self.assertRaises(ValueError):
                _decode_definitions(data)

    def test_rejects_bad_pilot_identity_name_and_skill_bounds(self):
        for relative, value in ((0, b'\xff'), (1, b'x' * 12),
                                (1, b'\xff\0'), (0x2f, bytes((99, 20)))):
            data = definitions_section()
            pointer = struct.unpack_from('<I', data, 0x493cd8 - 0x48a000)[0]
            offset = pointer - 0x48a000 + relative
            data[offset:offset + len(value)] = value
            with self.subTest(relative=relative), self.assertRaises(ValueError):
                _decode_definitions(data)

    def test_public_loader_rejects_missing_wrong_size_and_unrecognized_executable(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / 'CSTORM.EXE'
            with self.assertRaisesRegex(ValueError, 'missing'):
                load_herc_definitions(root)
            path.write_bytes(b'not executable')
            with self.assertRaisesRegex(ValueError, 'size'):
                load_herc_definitions(root)
            path.write_bytes(bytes(736256))
            with self.assertRaisesRegex(ValueError, 'checksum'):
                load_herc_definitions(root)

    def test_public_loader_reads_generated_verified_section_without_executing_it(self):
        import hashlib
        data = bytearray(736256)
        data[0x88a00:0xa5a00] = definitions_section()
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / 'CSTORM.EXE'
            path.write_bytes(data)
            with patch('cyberstorm.herc_data.EXECUTABLE_SHA256', hashlib.sha256(data).hexdigest()):
                result = load_herc_definitions(root)
            self.assertEqual(result.pilots[0].initial_piloting, 20)
            self.assertEqual(path.read_bytes(), data)

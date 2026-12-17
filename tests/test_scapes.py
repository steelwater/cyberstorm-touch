import struct
import unittest

from tools.verify_local import check_scape


def fixture(grid=10, side=129, depth=3, name=b'test'):
    header = struct.pack('<7I', 0, depth, 0, 0, 0, grid, side)
    return (b'\x88' * 4 + name + b'\0' + header
            + bytes(3 * grid**2 + 320) + b'\x99' * 4)


class ScapeTests(unittest.TestCase):
    def test_allocation_includes_output_and_both_input_regions(self):
        for grid, side, size in ((10, 129, 16941), (18, 257, 67021), (34, 513, 266637)):
            with self.subTest(grid=grid):
                self.assertEqual(check_scape(fixture(grid, side, name=b'x' * 79)), size)

    def test_header_must_fit_and_name_must_terminate_within_80_bytes(self):
        for bad in (b'', b'X' + fixture()[1:], fixture(name=b'x' * 80),
                    b'\x88' * 4 + b'x' * 79, fixture()[:36]):
            with self.assertRaisesRegex(ValueError, 'header'):
                check_scape(bad)

    def test_rejects_unsupported_or_inconsistent_dimensions_before_allocation(self):
        for bad in (fixture(depth=0xffffffff), fixture(side=128), fixture(side=130),
                    fixture(grid=2, side=1), fixture(side=0xffffffff)):
            with self.assertRaises(ValueError):
                check_scape(bad)

    def test_short_and_extended_payloads_fail_even_with_intact_trailers(self):
        data = fixture()
        for bad in (data[:-36] + data[-4:], data[:-4] + b'\0' + data[-4:],
                    data[:-1], data[:-4] + bytes(4)):
            with self.assertRaisesRegex(ValueError, 'extent or trailer'):
                check_scape(bad)

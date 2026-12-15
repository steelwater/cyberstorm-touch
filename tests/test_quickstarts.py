import struct
import unittest

from tools.verify_local import check_quickstart


class QuickstartTests(unittest.TestCase):
    def test_distribution_envelopes_require_matching_file_classes(self):
        for extension, kind in (('.CBS', 2), ('.CBM', 3)):
            data = struct.pack('<4sIII', b'CYB:', 0xca54, 0, kind) + bytes(29983) + b'END:'
            check_quickstart(data, extension)
            for bad in (data[:-1], data + b'x', data[:-4] + b'BAD!',
                        b'X' + data[1:], data[:12] + bytes(4) + data[16:]):
                with self.subTest(extension=extension, length=len(bad)), self.assertRaises(ValueError):
                    check_quickstart(bad, extension)
            with self.assertRaises(ValueError):
                check_quickstart(data, '.cbm' if kind == 2 else '.cbs')

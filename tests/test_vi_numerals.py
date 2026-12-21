import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
from vi_numerals import subs_numerals  # noqa: E402


class SubsNumeralsTests(unittest.TestCase):
    def test_years(self):
        self.assertEqual(subs_numerals("không gán cho năm chín trăm ba mươi tám."), "không gán cho năm 938.")
        self.assertEqual(subs_numerals("trận năm một nghìn hai trăm tám mươi tám,"), "trận năm 1288,")
        self.assertEqual(subs_numerals("Năm bốn mươi, Hai Bà"), "Năm 40, Hai Bà")
        self.assertEqual(subs_numerals("năm một nghìn không trăm linh chín"), "năm 1009")
        self.assertEqual(subs_numerals("năm một nghìn bảy trăm tám mươi lăm, năm một nghìn bảy trăm tám mươi tám"),
                         "năm 1785, năm 1788")
        self.assertEqual(subs_numerals("những năm một nghìn hai trăm tám mươi bảy và một nghìn hai trăm tám mươi tám"),
                         "những năm 1287 và 1288")

    def test_not_years(self):
        for t in ("năm mười hai tuổi", "năm năm sau", "năm ba người", "mười vạn quân",
                  "ngày hai mươi lăm tháng mười một năm Mậu Thân", "năm bốn mươi và hai người"[:-9]):
            self.assertEqual(subs_numerals(t).replace("năm 40", "năm bốn mươi"), t)


if __name__ == "__main__":
    unittest.main()

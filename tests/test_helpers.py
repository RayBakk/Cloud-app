import sys
import unittest

sys.path.insert(0, "web")
from helpers import classify, format_size  # noqa: E402


class HelperTests(unittest.TestCase):
    def test_classify(self):
        self.assertEqual(classify("shot.PNG"), "image")
        self.assertEqual(classify("clip.mp4"), "video")
        self.assertEqual(classify("notes.txt"), "file")

    def test_format_size(self):
        self.assertEqual(format_size(10), "1 KB")
        self.assertEqual(format_size(2048), "2 KB")
        self.assertEqual(format_size(3 * 1024 * 1024), "3.0 MB")


if __name__ == "__main__":
    unittest.main()

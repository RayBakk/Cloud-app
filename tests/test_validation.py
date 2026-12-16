import base64
import sys
import unittest

sys.path.insert(0, "api")
from validation import MAX_BYTES, ValidationError, parse_upload  # noqa: E402


def encode(raw):
    return base64.b64encode(raw).decode()


class ParseUploadTests(unittest.TestCase):
    def test_valid_upload(self):
        body = {"filename": "clip.mp4", "description": "my clip", "content_base64": encode(b"abc")}
        filename, description, data = parse_upload(body)
        self.assertEqual((filename, description, data), ("clip.mp4", "my clip", b"abc"))

    def test_rejects_bad_extension(self):
        body = {"filename": "virus.exe", "content_base64": encode(b"abc")}
        with self.assertRaises(ValidationError):
            parse_upload(body)

    def test_rejects_empty_file(self):
        body = {"filename": "a.png", "content_base64": ""}
        with self.assertRaises(ValidationError):
            parse_upload(body)

    def test_rejects_too_large(self):
        body = {"filename": "a.png", "content_base64": encode(b"x" * (MAX_BYTES + 1))}
        with self.assertRaises(ValidationError):
            parse_upload(body)

    def test_strips_path_from_filename(self):
        body = {"filename": "../../etc/a.png", "content_base64": encode(b"abc")}
        self.assertEqual(parse_upload(body)[0], "a.png")


if __name__ == "__main__":
    unittest.main()

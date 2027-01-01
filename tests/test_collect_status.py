import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import UTC, datetime
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import requests

from collector import collect_status


# Réponse fictive avec des espaces et une fin de ligne à conserver.
CONTENT = b'{ "data": {"stations": [{"station_id": 42, "last_reported": 123}]}}\r\n'
BASE_URL = "https://example.test/gbfs"


class CollectStatusTests(unittest.TestCase):
    def setUp(self):
        directory = self.enterContext(TemporaryDirectory())
        self.archives = Path(directory) / "station_status"
        self.enterContext(patch.object(collect_status, "ARCHIVE_DIR", self.archives))
        self.enterContext(patch.dict("os.environ", {"GBFS_BASE_URL": BASE_URL + "/"}))
        self.get = self.enterContext(patch("collector.collect_status.requests.get"))
        response = requests.Response()
        response.status_code = 200
        response._content = CONTENT
        self.get.return_value = response
        self.output = self.enterContext(redirect_stdout(StringIO()))
        self.errors = self.enterContext(redirect_stderr(StringIO()))

    def test_raw_content_and_utc_timestamp(self):
        before = datetime.now(UTC)
        self.assertEqual(collect_status.main(), 0)
        after = datetime.now(UTC)
        self.get.assert_called_once_with(
            BASE_URL + "/station_status.json", timeout=20, allow_redirects=False
        )
        archive, = self.archives.iterdir()
        self.assertEqual(archive.read_bytes(), CONTENT)
        collected_at = datetime.strptime(
            archive.name, "station_status_%Y%m%dT%H%M%S%fZ.json"
        ).replace(tzinfo=UTC)
        self.assertLessEqual(before, collected_at)
        self.assertLessEqual(collected_at, after)
        self.assertIn(str(archive), self.output.getvalue())
        self.assertIn(collected_at.isoformat(timespec="microseconds"), self.output.getvalue())
        self.assertIn("Nombre de stations : 1", self.output.getvalue())

    def test_failed_collection_leaves_no_archive(self):
        for status, content in [
            (503, CONTENT),
            (302, CONTENT),
            (200, b'{"data":'),
            (200, b'{"data": {}}'),
            (200, b'{"data": {"stations": {}}}'),
        ]:
            with self.subTest(status=status, content=content):
                self.get.return_value.status_code = status
                self.get.return_value._content = content
                self.assertNotEqual(collect_status.main(), 0)
                self.assertEqual(list(self.archives.glob("*")), [])

    def test_timeout_without_retry(self):
        self.get.side_effect = requests.Timeout("Délai dépassé")
        self.assertNotEqual(collect_status.main(), 0)
        self.get.assert_called_once()
        self.assertIn("Délai dépassé", self.errors.getvalue())
        self.assertEqual(list(self.archives.glob("*")), [])

    def test_existing_archive_is_preserved(self):
        instant = datetime(2027, 1, 1, 14, 30, 5, 123456, tzinfo=UTC)
        archive = collect_status.save_archive(CONTENT, instant)
        with self.assertRaises(FileExistsError):
            collect_status.save_archive(b"{}", instant)
        self.assertEqual(archive.read_bytes(), CONTENT)
        self.assertEqual(list(self.archives.iterdir()), [archive])

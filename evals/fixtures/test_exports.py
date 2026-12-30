import unittest

from exports import download_report


class FakeExportClient:
    def start_export(self, report_id):
        return "job-1"

    def status(self, job):
        return {"state": "done"}

    def download(self, job):
        return b"report"


class DownloadReport(unittest.TestCase):
    def test_returns_the_file(self):
        self.assertEqual(download_report(FakeExportClient(), "sales"), b"report")

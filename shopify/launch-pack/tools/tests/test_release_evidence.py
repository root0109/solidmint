from pathlib import Path
from tempfile import TemporaryDirectory
from time import time_ns
import unittest

from release_evidence import REQUIRED_REPORTS, record_success, require_current_evidence, source_digest


class ReleaseEvidenceTest(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.pack = Path(directory.name)
        self.catalogue = self.write('catalog/shopify-physical-product-drafts.csv', 'SKU\nSM-01\n')

    def write(self, relative, content):
        path = self.pack / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding='utf-8')
        return path

    def write_reports(self):
        for report in REQUIRED_REPORTS:
            self.write(report, '{}')

    def test_only_matching_source_and_report_bytes_can_be_packaged(self):
        with self.assertRaisesRegex(RuntimeError, 'No passing release evidence'):
            require_current_evidence(self.pack)
        self.write_reports()
        record_success(self.pack, source_digest(self.pack), started_ns=0)
        require_current_evidence(self.pack)
        self.write(REQUIRED_REPORTS[0], '{"changed":true}')
        with self.assertRaisesRegex(RuntimeError, 'Validation reports changed'):
            require_current_evidence(self.pack)
        self.write_reports()
        self.catalogue.write_text('SKU\nSM-02\n', encoding='utf-8')
        with self.assertRaisesRegex(RuntimeError, 'Build inputs changed'):
            require_current_evidence(self.pack)

    def test_success_refuses_reports_written_before_this_run(self):
        self.write_reports()
        later_than_report = max((self.pack / report).stat().st_mtime_ns for report in REQUIRED_REPORTS) + 1
        with self.assertRaisesRegex(RuntimeError, 'Missing or stale release report'):
            record_success(self.pack, source_digest(self.pack), started_ns=max(time_ns(), later_than_report))
        with self.assertRaisesRegex(RuntimeError, 'No passing release evidence'):
            require_current_evidence(self.pack)

    def test_success_refuses_inputs_changed_during_checks(self):
        before_checks = source_digest(self.pack)
        self.write('themes/source/sample/assets/theme.js', 'changed')
        with self.assertRaisesRegex(RuntimeError, 'changed while validation was running'):
            record_success(self.pack, before_checks, started_ns=0)

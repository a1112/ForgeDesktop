import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

SPEC = importlib.util.spec_from_file_location('fetch_arch', Path(__file__).parents[1] / 'fetch_arch_packages.py')
fetch = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(fetch)

ARCH_URL = 'https://archive.archlinux.org/repos/2026/08/01/core/os/x86_64/gcc-1-1-x86_64.pkg.tar.zst'


class ArchiveFetchTests(unittest.TestCase):
    def test_only_exact_archive_snapshot_and_package_names(self):
        good = ARCH_URL
        self.assertEqual(fetch.archive_filename(good), 'gcc-1-1-x86_64.pkg.tar.zst')
        for bad in (good.replace('https:', 'http:'), good.replace('/08/01/', '/08/02/'),
                    good.replace('gcc-1', '../gcc-1'), good + '?other',
                    good.replace('archive.archlinux.org', 'example.org')):
            with self.subTest(url=bad), self.assertRaises(ValueError):
                fetch.archive_filename(bad)

    def test_rejects_corrupt_cached_package(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / 'package'
            path.write_bytes(b'bad')
            self.assertFalse(fetch.valid_file(path, 3, '0' * 64))
            self.assertFalse(fetch.valid_file(path, 4, '0' * 64))
            self.assertFalse(fetch.valid_file(Path(root) / 'missing', 3, '0' * 64))

    def test_repeated_urls_emit_one_package_record(self):
        content = b'cached package fixture'
        filename = fetch.archive_filename(ARCH_URL)
        fields = {filename: {'NAME': ['gcc'], 'VERSION': ['1-1'], 'PGPSIG': ['c2ln'],
                             'CSIZE': [str(len(content))], 'LICENSE': ['GPL'],
                             'SHA256SUM': [hashlib.sha256(content).hexdigest()]}}
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            urls = root / 'urls'
            urls.write_text(f'{ARCH_URL}\n{ARCH_URL}\n')
            output = root / 'packages'
            output.mkdir()
            (output / filename).write_bytes(content)
            args = ['fetch_arch_packages.py', '--urls', str(urls), '--db', str(root),
                    '--output', str(output)]
            with mock.patch.object(sys, 'argv', args), \
                    mock.patch.object(fetch, 'metadata', return_value=fields), \
                    mock.patch.object(fetch.subprocess, 'run') as request, mock.patch('builtins.print'):
                fetch.main()
            request.assert_not_called()
            packages = json.loads((output / 'packages.json').read_bytes())['packages']
            self.assertEqual([package['url'] for package in packages], [ARCH_URL])

    def test_conflicting_urls_for_one_output_file_are_rejected_before_staging(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            urls = root / 'urls'
            urls.write_text(ARCH_URL + '\n' + ARCH_URL.replace('/core/', '/extra/') + '\n')
            output = root / 'packages'
            args = ['fetch_arch_packages.py', '--urls', str(urls), '--db', str(root),
                    '--output', str(output)]
            with mock.patch.object(sys, 'argv', args), \
                    self.assertRaisesRegex(ValueError, 'conflicting archive URLs'):
                fetch.main()
            self.assertFalse(output.exists())


if __name__ == '__main__':
    unittest.main()

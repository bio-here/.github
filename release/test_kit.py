import contextlib
import hashlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import kit


LINUX = 'x86_64-unknown-linux-gnu.tar.gz'
WINDOWS = 'x86_64-pc-windows-msvc.zip'
MAC = 'aarch64-apple-darwin.tar.gz'
DEST = Path('target/kit')
SHA = 'a' * 40


class KitTests(unittest.TestCase):
    def setUp(self):
        tmp = self.enterContext(tempfile.TemporaryDirectory(dir=Path.cwd()))
        self.enterContext(contextlib.chdir(tmp))
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))
        self.enterContext(patch('kit.subprocess.check_output', return_value=SHA + '\n'))
        self.enterContext(patch('kit.subprocess.run'))
        self.enterContext(patch.dict('os.environ', GITHUB_SHA=SHA, GITHUB_REF='refs/heads/main'))
        DEST.mkdir(parents=True)
        self.project('seq-here')

    def project(self, name):
        kit.os.environ['GITHUB_REPOSITORY'] = f'bio-here/{name}'
        Path('Cargo.toml').write_text(f'[package]\nname="{name}"\nversion="1.2.3"\n')
        credit = 'PLACE © Example'
        Path('PLACE-DATA.md').write_text(f'# Data\n\n{credit}\n', encoding='utf-8')
        Path('CHANGELOG.md').write_text(
            f'## 1.2.3\n[Guide](README.md#usage)\n{credit} [Data](PLACE-DATA.md)\n', encoding='utf-8')
        self.prefix = f'{name}-v1.2.3-'

    def bundles(self, *targets):
        paths = [DEST / (self.prefix + target) for target in targets]
        for path in paths:
            path.write_bytes(path.name.encode() + b'\x00\xff')
        return paths

    def check_kit(self, mac):
        paths = self.bundles(LINUX, WINDOWS, MAC) if mac else self.bundles(LINUX, WINDOWS)
        kit.main(['--include-macos'] if mac else [])
        expected = ''.join(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n'
                           for p in sorted(paths))
        self.assertEqual((DEST / 'SHA256SUMS').read_bytes(), expected.encode())
        notes = (DEST / 'NOTES.md').read_text(encoding='utf-8')
        self.assertEqual('Apple Silicon binary is not included' in notes, not mac)
        return notes

    def test_default(self):
        self.assertIn(f'/blob/{SHA}/README.md#usage', self.check_kit(False))

    def test_tagged_with_mac(self):
        self.project('placecare')
        kit.os.environ['GITHUB_REF'] = 'refs/tags/v1.2.3'
        notes = self.check_kit(True)
        self.assertIn('/blob/v1.2.3/PLACE-DATA.md', notes)
        self.assertIn('PLACE © Example', notes)

    def reject(self, mac=False):
        with self.assertRaises(SystemExit):
            kit.main(['--include-macos'] if mac else [])
        for output in ('NOTES.md', 'SHA256SUMS'):
            self.assertFalse((DEST / output).exists())

    def test_missing_and_unrequested(self):
        for target in (WINDOWS, LINUX):
            path, = self.bundles(target)
            self.reject()
            path.unlink()
        self.bundles(LINUX, WINDOWS)
        self.reject(mac=True)
        self.bundles(MAC)
        self.reject()

    def test_wrong_name_version_and_extra(self):
        self.bundles(LINUX)
        for filename in (self.prefix + WINDOWS + '.zip', 'seq-here-v1.2.4-' + WINDOWS):
            path = DEST / filename
            path.write_bytes(b'x')
            self.reject()
            path.unlink()
        self.bundles(WINDOWS)
        (DEST / 'extra').touch()
        self.reject()

    def test_invalid_archives(self):
        linux, _, mac = self.bundles(LINUX, WINDOWS, MAC)
        mac.write_bytes(b'')
        self.reject(mac=True)
        mac.unlink()
        linux.unlink()
        linux.mkdir()
        self.reject()

    def test_symlink(self):
        linux, _ = self.bundles(LINUX, WINDOWS)
        try:
            (DEST / (self.prefix + MAC)).symlink_to(linux.name)
        except OSError as exc:
            self.skipTest(str(exc))
        self.reject(mac=True)


if __name__ == '__main__':
    unittest.main()

import contextlib
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import collect_macos as apple


class MacCollectorTests(unittest.TestCase):
    def setUp(self):
        tmp = self.enterContext(tempfile.TemporaryDirectory(dir=Path.cwd()))
        self.enterContext(contextlib.chdir(tmp))
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))
        self.enterContext(patch.dict('os.environ', GITHUB_REPOSITORY='bio-here/seq-here',
                                    GITHUB_EVENT_NAME='push', GITHUB_SHA='a' * 40,
                                    GITHUB_REF_NAME='dev', GITHUB_REF='refs/heads/dev'))
        Path('Cargo.toml').write_text('[package]\nname="seq-here"\nversion="1.2.3"\n')
        self.path = Path('target/kit/seq-here-v1.2.3-aarch64-apple-darwin.tar.gz')
        self.path.parent.mkdir(parents=True)
        self.run_info = dict(path='.github/workflows/macos.yml', id=17,
                             head_repository={'full_name': 'bio-here/seq-here'},
                             head_sha='a' * 40, head_branch='dev', event='push',
                             status='completed', conclusion='success')

    def check(self, *, run=None, digest=None, expired=False, filename=None):
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, 'w') as z:
            z.writestr(filename or self.path.name, b'archive bytes')
        data = buffer.getvalue()
        artifact = dict(name='native-' + apple.TARGET, id=19, expired=expired,
                        digest=digest or 'sha256:' + hashlib.sha256(data).hexdigest())
        with patch.object(apple, 'api', side_effect=[
            json.dumps(dict(workflow_runs=[run or self.run_info])),
            json.dumps(dict(artifacts=[artifact])), data,
        ]) as api:
            apple.main()
            return api.call_count

    def test_matching_success(self):
        self.assertEqual(self.check(), 3)
        self.assertEqual(self.path.read_bytes(), b'archive bytes')

    def test_no_wait_and_no_cross_run_fallback(self):
        for fields in [dict(status='queued', conclusion=None), dict(conclusion='cancelled'),
                       dict(conclusion='failure'), dict(head_sha='b' * 40),
                       dict(head_branch='v1.2.3'), dict(event='pull_request'),
                       dict(path='.github/workflows/another.yml'),
                       dict(head_repository={'full_name': 'another/seq-here'})]:
            with self.subTest(fields=fields):
                self.assertEqual(self.check(run=self.run_info | fields), 1)
                self.assertFalse(self.path.exists())

    def test_invalid_or_missing_download_does_not_pollute_kit(self):
        self.check(digest='sha256:' + '0' * 64)
        self.check(expired=True)
        self.check(filename='other.tar.gz')
        with patch.object(apple, 'api', side_effect=TimeoutError):
            apple.main()
        self.assertEqual(list(self.path.parent.iterdir()), [])


if __name__ == '__main__':
    unittest.main()

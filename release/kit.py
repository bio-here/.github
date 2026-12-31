"""Assemble a release kit in a Bio-Here CLI checkout."""

import argparse
import hashlib
import os
from pathlib import Path
import re
import subprocess
import tomllib


TARGETS = {
    'x86_64-unknown-linux-gnu': 'tar.gz',
    'x86_64-pc-windows-msvc': 'zip',
}


def metadata():
    package = tomllib.loads(Path('Cargo.toml').read_text(encoding='utf-8'))['package']
    name, version = package['name'], package['version']
    if name not in {'placecare', 'seq-here'} or os.environ['GITHUB_REPOSITORY'] != f'bio-here/{name}':
        raise SystemExit('Unexpected crate or repository')
    if not re.fullmatch(r'(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}', version):
        raise SystemExit('Expected a stable Cargo version')
    tag = 'v' + version
    ref = os.environ['GITHUB_REF']
    if ref.startswith('refs/tags/'):
        if ref != f'refs/tags/{tag}':
            raise SystemExit('Tag does not match Cargo.toml')
        subprocess.run(['git', 'merge-base', '--is-ancestor', 'HEAD', 'origin/main'], check=True)
    elif ref not in {'refs/heads/dev', 'refs/heads/main'}:
        raise SystemExit('Use dev or main for a rehearsal')
    return name, tag


def release_notes(name, tag, sha, tagged):
    changelog = Path('CHANGELOG.md').read_text(encoding='utf-8')
    entry = re.split(r'^## ', changelog, maxsplit=2, flags=re.MULTILINE)[1]
    heading, _, notes = entry.partition('\n')
    if heading not in {tag[1:], tag[1:] + ' (unreleased)'} or not notes.strip():
        raise SystemExit('First changelog entry must describe the selected version')
    if tagged and heading.endswith('(unreleased)'):
        raise SystemExit('Finalize the changelog before tagging')
    root = f'https://github.com/bio-here/{name}/blob/{tag if tagged else sha}/'
    notes = re.sub(r'\]\((README\.md|PLACE-DATA\.md)(?=[#)])', '](' + root + r'\1', notes)
    if name == 'placecare':
        credit = Path('PLACE-DATA.md').read_text(encoding='utf-8').splitlines()[2]
        if not credit.startswith('PLACE © ') or credit not in notes or root + 'PLACE-DATA.md' not in notes:
            raise SystemExit('Missing PLACE credit or data notice link')
    return (f'Built from `{sha}`. Verify the downloads with `sha256sum -c SHA256SUMS` '
            '(macOS: `shasum -a 256 -c SHA256SUMS`).\n\n' + notes.strip() + '\n')


def main(argv=None):
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--include-macos', action='store_true',
                        help='Require the Apple Silicon bundle in addition to Linux and Windows')
    args = parser.parse_args(argv)
    name, tag = metadata()
    sha = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    if sha != os.environ['GITHUB_SHA']:
        raise SystemExit('Checkout does not match the triggering commit')
    notes = release_notes(name, tag, sha, os.environ['GITHUB_REF'].startswith('refs/tags/'))
    dest = Path('target/kit')
    expected = {f'{name}-{tag}-{target}.{suffix}' for target, suffix in TARGETS.items()}
    if args.include_macos:
        expected.add(f'{name}-{tag}-aarch64-apple-darwin.tar.gz')
    else:
        notes += '\nThe macOS Apple Silicon binary is not included in this release.\n'
    if {p.name for p in dest.iterdir()} != expected:
        raise SystemExit('Expected exactly: ' + ', '.join(sorted(expected)))
    checksums = []
    for filename in sorted(expected):
        archive = dest / filename
        if archive.is_symlink() or not archive.is_file() or not archive.stat().st_size:
            raise SystemExit(f'Invalid archive: {filename}')
        with archive.open('rb') as stream:
            digest = hashlib.file_digest(stream, 'sha256').hexdigest()
        checksums.append(f'{digest}  {filename}\n')
    (dest / 'SHA256SUMS').write_text(''.join(checksums), encoding='utf-8', newline='\n')
    (dest / 'NOTES.md').write_text(notes, encoding='utf-8', newline='\n')
    print(''.join(checksums), end='')


if __name__ == '__main__':
    main()

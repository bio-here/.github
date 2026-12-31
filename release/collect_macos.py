"""Pick up an already verified optional build. Never wait for a runner."""

import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import zipfile

import kit


TARGET = 'aarch64-apple-darwin'


def api(path):
    repo = os.environ['GITHUB_REPOSITORY']
    return subprocess.check_output(['gh', 'api', f'repos/{repo}/actions/{path}'], timeout=15)


def select_run(runs, env):
    # A dev rehearsal and a tag build can point to the very same commit.
    for run in runs:
        if (run['path'] == '.github/workflows/macos.yml'
                and run['head_repository']['full_name'] == env['GITHUB_REPOSITORY']
                and run['head_sha'] == env['GITHUB_SHA']
                and run['head_branch'] == env['GITHUB_REF_NAME']
                and run['event'] == env['GITHUB_EVENT_NAME']):
            return run
    return None


def unpack(data, digest, filename):
    if 'sha256:' + hashlib.sha256(data).hexdigest() != digest:
        raise ValueError('Actions artifact digest mismatch')
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        if archive.namelist() != [filename]:
            raise ValueError('Unexpected Apple Silicon archive contents')
        bundle = archive.read(filename)
        if not bundle:
            raise ValueError('Empty Apple Silicon bundle')
        return bundle


def collect():
    env = os.environ
    name, tag = kit.metadata()
    query = f"runs?head_sha={env['GITHUB_SHA']}&event={env['GITHUB_EVENT_NAME']}&per_page=100"
    run = select_run(json.loads(api(query))['workflow_runs'], env)
    if not run or run['conclusion'] != 'success':
        status = (run['conclusion'] or run['status']) if run else 'not found'
        print(f'::warning::Optional macOS workflow: {status}. Shipping Linux and Windows only.')
        return
    artifacts = json.loads(api(f"runs/{run['id']}/artifacts"))['artifacts']
    artifact, = [a for a in artifacts if a['name'] == 'native-' + TARGET and not a['expired']]
    filename = f'{name}-{tag}-{TARGET}.tar.gz'
    bundle = unpack(api(f"artifacts/{artifact['id']}/zip"), artifact['digest'], filename)
    staged = Path('target') / filename
    staged.write_bytes(bundle)
    staged.replace(Path('target/kit') / filename)
    print(f"Included verified Apple Silicon archive from run {run['id']}")


def main():
    try:
        collect()
    except (OSError, ValueError, KeyError, TypeError, zipfile.BadZipFile, subprocess.SubprocessError) as exc:
        print(f'::warning::Optional macOS download unavailable ({type(exc).__name__}). Shipping Linux and Windows only.')


if __name__ == '__main__':
    main()

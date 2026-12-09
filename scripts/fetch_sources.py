"""Fetch pinned, hash-checked public build inputs into this repository's _work directory."""
from pathlib import Path
import hashlib, json, sys, tarfile, urllib.request

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = json.loads((ROOT/'manifest.json').read_text(encoding='utf-8'))
DOWNLOADS = ROOT/'_work/downloads'
SOURCES = ROOT/'_work/sources'
DOWNLOADS.mkdir(parents=True, exist_ok=True)
SOURCES.mkdir(parents=True, exist_ok=True)

def fetch(spec):
    archive = DOWNLOADS/(spec['folder']+'.tar.gz')
    if not archive.exists():
        temporary = archive.with_suffix('.part')
        urllib.request.urlretrieve(spec['url'], temporary)
        temporary.replace(archive)
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    if digest != spec['sha256']:
        raise ValueError(f'Archive checksum mismatch: {archive.name}; remove it before retrying')
    target = SOURCES/spec['folder']
    if not target.exists():
        with tarfile.open(archive) as source:
            source.extractall(SOURCES, filter='data')
    print(f'Verified {spec["folder"]}', flush=True)

if __name__ == '__main__':
    apps = sys.argv[1:] or list(MANIFEST['apps'])
    for app in apps:
        if app not in MANIFEST['apps']:
            raise ValueError(f'Unknown app: {app}')
        fetch(MANIFEST['apps'][app]['source'])
        fetch(MANIFEST['apps'][app]['fonts'])
    # craft-proof in VectorCraft also embeds the shared language-data directory.
    fetch(MANIFEST['i18n'])

#!/usr/bin/env python3
"""One-time copy of the site's images from the old WordPress media library.

    python fetch_media.py

Reads media-manifest.txt (one path per line, relative to wp-content/uploads/)
and saves each file into uploads/ with the same folders. Files already
downloaded are skipped, so it is safe to run again. Uses only Python's
standard library.
"""
import shutil, subprocess, sys, time, urllib.parse, urllib.request
from pathlib import Path

SOURCE = 'https://www.hackingfounders.com/wp-content/uploads/'
ROOT = Path(__file__).parent
DEST = ROOT / 'uploads'


UA = 'Mozilla/5.0 (HackingFounders media import)'


def download(url):
    """Try Python first; fall back to curl (helps on Macs where Python has no SSL certificates set up)."""
    try:
        req = urllib.request.Request(url, headers={'User-Agent': UA})
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()
    except Exception as first_error:
        if not shutil.which('curl'):
            raise
        res = subprocess.run(['curl', '-fsSL', '--max-time', '60', '-A', UA, url], capture_output=True)
        if res.returncode != 0:
            raise RuntimeError(f'{first_error}; curl: {res.stderr.decode(errors="ignore").strip()}')
        data = res.stdout
    if not data:
        raise ValueError('empty file')
    return data


def main():
    paths = [l.strip() for l in (ROOT / 'media-manifest.txt').read_text().splitlines() if l.strip()]
    ok, skipped, failed = 0, 0, []
    for rel in paths:
        target = DEST / rel
        if target.exists() and target.stat().st_size > 0:
            skipped += 1
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        url = SOURCE + urllib.parse.quote(rel)
        try:
            data = download(url)
            target.write_bytes(data)
            ok += 1
            print(f'  saved   {rel} ({len(data) // 1024} KB)')
        except Exception as e:  # keep going, report at the end
            failed.append(f'{rel}: {e}')
            print(f'  FAILED  {rel}: {e}')
        time.sleep(0.3)
    print(f'\nDownloaded {ok}, already had {skipped}, failed {len(failed)}.')
    if failed:
        print('These could not be downloaded:\n  ' + '\n  '.join(failed))
        sys.exit(1)


if __name__ == '__main__':
    main()

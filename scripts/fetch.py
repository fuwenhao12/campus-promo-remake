"""Download image URLs into one folder and report what arrived.
usage: fetch.py <outdir> <referer> <name=url> [<name=url> ...]
Non-ASCII characters in a URL are percent-encoded; each file is reported with its pixel size."""
import sys
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image

outdir, referer = Path(sys.argv[1]), sys.argv[2]
outdir.mkdir(parents=True, exist_ok=True)
for item in sys.argv[3:]:
    name, url = item.split('=', 1)
    safe = urllib.parse.quote(url, safe=':/?=&%')
    req = urllib.request.Request(safe, headers={
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36',
        'Referer': referer,
    })
    try:
        data = urllib.request.urlopen(req, timeout=60).read()
        dst = outdir / name
        dst.write_bytes(data)
        im = Image.open(dst)
        print('%-28s %9d B  %dx%d' % (name, len(data), im.width, im.height))
    except Exception as e:  # noqa: BLE001
        print('%-28s FAILED %r' % (name, e))

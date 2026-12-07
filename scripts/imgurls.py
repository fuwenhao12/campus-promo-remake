"""List images embedded in saved HTML pages, with the text around each one.
usage: imgurls.py <html file> [<html file> ...]
Only prints what the page contains; nothing is fetched."""
import re
import sys

for path in sys.argv[1:]:
    raw = open(path, 'rb').read()
    m = re.search(rb'charset=["\']?([\w-]+)', raw[:4000])
    enc = (m.group(1).decode() if m else 'utf-8').lower()
    if enc in ('gb2312', 'gbk'):
        enc = 'gb18030'
    try:
        html = raw.decode(enc, errors='replace')
    except LookupError:
        html = raw.decode('utf-8', errors='replace')
    print('=' * 20, path, enc, len(raw))
    for im in re.finditer(r'<img\b[^>]*>', html, flags=re.I):
        tag = im.group(0)
        src = re.search(r'(?:data-src|data-original|src)=["\']([^"\']+)', tag, flags=re.I)
        alt = re.search(r'alt=["\']([^"\']*)', tag, flags=re.I)
        if not src:
            continue
        after = re.sub(r'<[^>]+>', ' ', html[im.end():im.end() + 400])
        after = re.sub(r'\s+', ' ', after).strip()[:70]
        print('  ', src.group(1)[:150], '| alt:', (alt.group(1) if alt else '')[:40], '| after:', after)

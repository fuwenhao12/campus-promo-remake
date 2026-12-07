"""Contact sheets: sheet.py <src_dir> <out_dir> <cols> <rows> <cell_w> <cell_h> <glob_prefix> [fps] [start_index]"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

src = Path(sys.argv[1])
out = Path(sys.argv[2])
cols, rows = int(sys.argv[3]), int(sys.argv[4])
cw, ch = int(sys.argv[5]), int(sys.argv[6])
prefix = sys.argv[7]
fps = float(sys.argv[8]) if len(sys.argv) > 8 else 2.0
out.mkdir(parents=True, exist_ok=True)

files = sorted(src.glob(prefix))
font = ImageFont.truetype('C:/Windows/Fonts/consola.ttf', 22)
per = cols * rows
tag = prefix.replace('*', '').replace('.', '_') or 'sheet'
for s in range(0, len(files), per):
    sheet = Image.new('RGB', (cols * cw, rows * ch), 'black')
    d = ImageDraw.Draw(sheet)
    for k, f in enumerate(files[s:s + per]):
        im = Image.open(f).convert('RGB').resize((cw, ch), Image.LANCZOS)
        x, y = (k % cols) * cw, (k // cols) * ch
        sheet.paste(im, (x, y))
        label = '%s t=%.1fs' % (f.stem, (s + k) / fps)
        d.rectangle([x, y, x + len(label) * 13 + 12, y + 30], fill=(0, 0, 0))
        d.text((x + 6, y + 3), label, fill=(255, 255, 0), font=font)
    sheet.save(out / ('%s_%02d.png' % (tag, s // per)))
print('files=%d sheets=%d' % (len(files), (len(files) + per - 1) // per))

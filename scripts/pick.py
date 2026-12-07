"""Pick specific frames into a grid: pick.py <src_dir> <out_png> <cols> <cell_w> <cell_h> <stem1,stem2,...> [fps]"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

src = Path(sys.argv[1])
out = Path(sys.argv[2])
cols = int(sys.argv[3])
cw, ch = int(sys.argv[4]), int(sys.argv[5])
stems = sys.argv[6].split(',')
rows = (len(stems) + cols - 1) // cols
font = ImageFont.truetype('C:/Windows/Fonts/consola.ttf', 22)
sheet = Image.new('RGB', (cols * cw, rows * ch), 'black')
d = ImageDraw.Draw(sheet)
for k, stem in enumerate(stems):
    files = sorted(src.glob(stem + '.*'))
    if not files:
        continue
    im = Image.open(files[0]).convert('RGB')
    im = im.resize((cw, ch), Image.LANCZOS)
    x, y = (k % cols) * cw, (k // cols) * ch
    sheet.paste(im, (x, y))
    d.rectangle([x, y, x + 150, y + 30], fill=(0, 0, 0))
    d.text((x + 6, y + 3), stem, fill=(255, 255, 0), font=font)
sheet.save(out)
print('ok', len(stems))

"""Contact sheet for images from different folders: contact.py <out_png> <cols> <cell_w> <path,path,...>
Each image is letterboxed into a square-ish cell with its file name drawn on top."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

out = Path(sys.argv[1])
cols = int(sys.argv[2])
cw = int(sys.argv[3])
ch = cw * 9 // 16
paths = [Path(p) for p in sys.argv[4].split(',')]
rows = (len(paths) + cols - 1) // cols
font = ImageFont.truetype('C:/Windows/Fonts/consola.ttf', 20)
sheet = Image.new('RGB', (cols * cw, rows * ch), 'black')
d = ImageDraw.Draw(sheet)
for i, p in enumerate(paths):
    try:
        im = Image.open(p).convert('RGB')
    except Exception as e:  # noqa: BLE001
        im = Image.new('RGB', (cw, ch), 'red')
        print('ERR', p, e)
    im.thumbnail((cw, ch), Image.LANCZOS)
    x, y = (i % cols) * cw, (i // cols) * ch
    sheet.paste(im, (x + (cw - im.width) // 2, y + (ch - im.height) // 2))
    label = '%s %dx%d' % (p.name[:40], Image.open(p).width, Image.open(p).height)
    d.rectangle([x, y, x + 12 + 10 * len(label), y + 28], fill='black')
    d.text((x + 6, y + 3), label, font=font, fill='yellow')
sheet.save(out)
print('ok', len(paths), sheet.size)

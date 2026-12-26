#!/usr/bin/env python3
"""Draw the Steropes wallet icons (original art: a gold lightning bolt on a navy disc).
Usage: make_icons.py <out-dir>   Needs Pillow and ImageMagick (convert) for .xpm."""
import sys, pathlib, subprocess
from PIL import Image, ImageDraw, ImageFont

out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
NAVY, NAVY2, GOLD, GOLD2 = (18, 30, 58), (34, 58, 104), (247, 190, 52), (255, 226, 130)

def disc(size, testnet=False):
    S = 1024
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # navy disc with a lighter inner ring
    d.ellipse((24, 24, S - 24, S - 24), fill=NAVY2 if not testnet else (60, 60, 60))
    d.ellipse((72, 72, S - 72, S - 72), fill=NAVY if not testnet else (35, 35, 35))
    d.ellipse((24, 24, S - 24, S - 24), outline=GOLD, width=22)
    # lightning bolt
    bolt = [(585, 150), (330, 560), (490, 560), (420, 880), (705, 440), (540, 440), (640, 150)]
    d.polygon(bolt, fill=GOLD)
    # highlight on the bolt's upper half
    d.polygon([(585, 150), (640, 150), (560, 330), (520, 330)], fill=GOLD2)
    return im.resize((size, size), Image.LANCZOS)

def with_word(base, word='STEROPES'):
    W, H = 1024, 1273
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    im.paste(base, (0, 0), base)
    d = ImageDraw.Draw(im)
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 150)
    w = d.textlength(word, font=font)
    d.text(((W - w) / 2, 1065), word, font=font, fill=NAVY2)
    return im

big = disc(1024)
with_word(big).save(out / 'bitcoin.png')
with_word(big).save(out / 'bitcoin_splash.png')
disc(256).save(out / 'bitcoin_noletters.png')
disc(256, testnet=True).save(out / 'bitcoin_noletters_testnet.png')
ico_sizes = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
disc(256).save(out / 'bitcoin.ico', sizes=ico_sizes)
disc(256, testnet=True).save(out / 'bitcoin_testnet.ico', sizes=ico_sizes)
disc(1024).save(out / 'bitcoin.icns')
for n in (16, 32, 64, 128, 256):
    disc(n).save(out / f'bitcoin{n}.png')
    subprocess.run(['convert', str(out / f'bitcoin{n}.png'), str(out / f'bitcoin{n}.xpm')], check=True)
# installer pictures
hdr = Image.new('RGB', (150, 57), (255, 255, 255)); hdr.paste(disc(49), (95, 4), disc(49)); hdr.save(out / 'nsis-header.bmp')
wiz = Image.new('RGB', (164, 314), NAVY); wiz.paste(disc(132), (16, 40), disc(132))
dw = ImageDraw.Draw(wiz); f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20)
dw.text(((164 - dw.textlength('STEROPES', font=f)) / 2, 200), 'STEROPES', font=f, fill=GOLD); wiz.save(out / 'nsis-wizard.bmp')
print('icons written to', out)

"""Dessine favicon.png, l'icône du site : les initiales au stylo. Usage : python3 _outils/icone.py [feuille|cahier] [sortie]"""
import io, os, sys
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
ICI = os.path.dirname(os.path.abspath(__file__))
style = sys.argv[1] if len(sys.argv) > 1 else 'feuille'
sortie = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ICI, '../favicon.png')
f = TTFont(os.path.join(ICI, '../feuille/polices/ecriture-gras.woff2')); f.flavor = None
police = io.BytesIO(); f.save(police); police.seek(0)
N = 192 * 4  # dessiné quatre fois plus grand, puis réduit
fond, dos, encre = ('#24439a', '#162c68', '#ffffff') if style == 'cahier' else ('#ffffff', '#c8304a', '#1c3fa8')
im = Image.new('RGB', (N, N), fond); d = ImageDraw.Draw(im)
if style == 'cahier':
    d.rectangle((0, 0, N * .13, N), fill=dos); gauche = .13
else:
    for i in range(1, 5): d.rectangle((0, N * i / 5 - 5, N, N * i / 5 + 5), fill='#d5dcf6'); d.rectangle((N * i / 5 - 5, 0, N * i / 5 + 5, N), fill='#d5dcf6')
    gauche = 0
p, gras = ImageFont.truetype(police, 100), .012 * N
b = d.textbbox((0, 0), 'MF', font=p, anchor='ls')
t = 100 * min(N * (.98 - gauche) * .84 / (b[2] - b[0]), N * .74 / (b[3] - b[1])) * .97
police.seek(0); p = ImageFont.truetype(police, t); b = d.textbbox((0, 0), 'MF', font=p, anchor='ls', stroke_width=gras)
x = N * (gauche + 1) / 2 - (b[0] + b[2]) / 2; y = N / 2 - (b[1] + b[3]) / 2
d.text((x, y), 'MF', font=p, fill=encre, anchor='ls', stroke_width=gras, stroke_fill=encre)
coins = Image.new('L', (N, N), 0); ImageDraw.Draw(coins).rounded_rectangle((0, 0, N - 1, N - 1), N * .17, fill=255)
im.putalpha(coins); im.resize((192, 192), Image.LANCZOS).save(sortie, optimize=True)

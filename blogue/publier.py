#!/usr/bin/env python3
"""Publie les articles d'une semaine du blogue FxV.
Usage : FXV_REPO=/chemin/site-fxv python3 publier.py 2026-12-23
Lit manifest.json, copie les images (jpg 1200x630 + webp 800x450),
génère les pages avec publish_lib.publish, puis corrige les espaces insécables."""
import json, os, re, sys, shutil
from PIL import Image, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ['FXV_REPO']
sys.path.insert(0, HERE)
import publish_lib
MOIS = ['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre']
day = sys.argv[1]
y, m, d = map(int, day.split('-'))
date_fr = f"{d}{'er' if d == 1 else ''} {MOIS[m-1]} {y}"
arts = json.load(open(os.path.join(HERE, 'manifest.json')))[day]
for a in arts:
    s = a['slug']
    src = os.path.join(HERE, 'img', s + '.jpg')
    if not os.path.exists(src):
        sys.exit(f'IMAGE MANQUANTE : img/{s}.jpg')
    if not a['alt']:
        sys.exit(f'TEXTE ALTERNATIF MANQUANT pour {s}')
    im = Image.open(src).convert('RGB')
    ImageOps.fit(im, (1200, 630), Image.LANCZOS).save(f'{REPO}/img/blogue/{s}.jpg', quality=82, progressive=True)
    ImageOps.fit(im, (800, 450), Image.LANCZOS).save(f'{REPO}/img/blogue/{s}-800.webp', quality=80)
    publish_lib.publish(s, os.path.join(HERE, f'blogue-{s}.html'), a['seo_title'], a['meta'], a['h1'],
                        a['cat'], a['cat_id'], a['minutes'], a['alt'], a['card_title'], a['card_desc'],
                        a['related'], day, date_fr)
    p = f'{REPO}/blogue/{s}.html'
    t = open(p).read()
    t = re.sub(r'(<h1 class="post__title">)(.*?)(</h1>)', lambda mm: mm.group(1) + mm.group(2).replace(' :', '&nbsp;:') + mm.group(3), t, count=1)
    open(p, 'w').write(t)
    idx = open(f'{REPO}/blogue/index.html').read()
    idx = re.sub(r'(<a href="/blogue/' + re.escape(s) + r'">.*?<span class="post-card__title">)(.*?)(</span>)',
                 lambda mm: mm.group(1) + mm.group(2).replace(' :', '&nbsp;:') + mm.group(3), idx, count=1, flags=re.S)
    open(f'{REPO}/blogue/index.html', 'w').write(idx)
print('Publié :', ', '.join(a['slug'] for a in arts), '—', date_fr)

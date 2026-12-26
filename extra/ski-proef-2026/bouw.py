"""Proef van het nieuwe skiën (skien.py) op de nieuwe piste (piste.py): drie shots. Schrijft s1..s3.json en film.json.

  python bouw.py && python ../../animatie-studio/plak.py film.json uit.mp4
"""
import json
import os

M = os.path.dirname(os.path.abspath(__file__))
PISTE = dict(zaad=1, bord='blauw', dingen=[['kanon', 27, 'links'], ['hooihut', 58, 'links'], ['kanon', 74, 'rechts']])
LACH = dict(mond=[0, .1, .9])
resi_ = lambda **k: dict(uitrusting='resi', skien={**dict(gezicht=dict(mond=[0, .2, .8], sjaal=1), wolk=.8, diep=.7), **k})
onkel = lambda **k: dict(uitrusting='ski', skien={**dict(gezicht=LACH), **k})


def schrijf(n, duur, camera, leden, piste=PISTE):
    s = dict(formaat='reel', duur=duur, stijl='jaren50', vloeiend=True, crf=14, maat=False, lagen=[dict(soort='groep', piste=piste, camera=camera, leden=leden)])
    json.dump(s, open(f'{M}/{n}.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)


# 1. hij komt op ons af, Resi in zijn spoor
schrijf('s1', 6.2, dict(volg='onkel', kant='voor', afstand=dict(lijn=[[0, 8.2], [4, 5.6], [6.2, 5.2]]), hoog=2.2, hoogte=5.6),
        dict(resi=resi_(van=[-.35, -4.6], snelheid=6.4, bocht=1.55, hoek=40, fase=.30), onkel=onkel(van=[.2, 0], snelheid=6.4, bocht=1.55, hoek=43, fase=.55)))
# 2. achter hem aan het dal in
schrijf('s2', 5.0, dict(volg='onkel', kant='achter', afstand=5.4, hoog=2.3, hoogte=5.4), dict(onkel=onkel(van=[0, 44], snelheid=7.4, bocht=1.45, hoek=43, fase=.2)))
# 3. remmen, vlak voor de kijker
schrijf('s3', 4.3, dict(volg='onkel', kant='voor', afstand=dict(lijn=[[0, 7.6], [2.6, 5.4]]), hoog=1.7, hoogte=5.0, kijk=1.0),
        dict(onkel=onkel(van=[-.2, 86], snelheid=6.8, bocht=1.4, hoek=42, fase=.35, stop=2.0, stopkant='R',
                         gezicht=[[0, LACH], [3.5, dict(mond=[0, .5, .8], verr=.6)]])))
json.dump(dict(scenes=[dict(bestand=f's{i}.json') for i in (1, 2, 3)], overgang=.2,
               muziek=dict(bestand='../../muziek/oesterreich-ausm-bilderbuch.mp3', volume=.5, uitvloeien=1.5), wind=[[0, 15.6, .8]]), open(f'{M}/film.json', 'w'), indent=1)

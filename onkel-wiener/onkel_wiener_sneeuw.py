"""Sneeuwverwachting met Onkel Wiener (story 1080x1920): hoeveel verse sneeuw valt er de komende 3 dagen?
Per gebied groeit de sneeuw op de berg; het gebied met de meeste sneeuw krijgt een ster.

Gebruik (op de pc):
  python onkel_wiener_sneeuw.py --uit C:\\pad\\story-sneeuw.mp4 --muziek C:\\pad\\kit\\muziek ^
      --tts-python C:\\Users\\Robbert\\Tools\\edge-tts-venv\\Scripts\\python.exe
Opties: --data sneeuw.json (eigen cijfers: [{"naam","uitspraak","cm"}]), --dagen 3, --geen-stem.
De cijfers komen van Open-Meteo (verwachting op berghoogte), het zijn dus geen gemeten sneeuwhoogtes.
"""
import datetime, json, random, urllib.request
import ow_film
from onkel_wiener_weer import GEBIEDEN, DAGEN, MAANDEN, getal

def haal_sneeuw(dagen):
    url = ('https://api.open-meteo.com/v1/forecast?latitude=' + ','.join(str(g[1]) for g in GEBIEDEN) +
           '&longitude=' + ','.join(str(g[2]) for g in GEBIEDEN) + '&elevation=' + ','.join(str(g[3]) for g in GEBIEDEN) +
           f'&daily=snowfall_sum&timezone=Europe%2FVienna&forecast_days={dagen}')
    try:
        data = json.load(urllib.request.urlopen(url, timeout=30))
    except Exception as e:
        raise SystemExit(f'Open-Meteo gaf geen cijfers ({e}). Probeer het later opnieuw of geef --data mee.')
    if isinstance(data, dict): data = [data]
    return [dict(naam=g[0], uitspraak=g[5], cm=round(sum(v or 0 for v in d['daily']['snowfall_sum'])))
            for g, d in zip(GEBIEDEN, data)]

def zin(g):
    n, u, cm = g['naam'], g['uitspraak'], g['cm']
    if cm == 0: k = [('{n}: geen verse sneeuw. Maar de pistes liggen er!', '{u}: geen verse sneeuw. Maar de pistes liggen er!')]
    elif cm < 5: k = [('{n}: een laagje van {c} cm. Alle beetjes helpen!', '{u}: een laagje van {w} centimeter. Alle beetjes helpen!')]
    elif cm < 20: k = [('{n}: {c} cm erbij. Prima!', '{u}: {w} centimeter erbij. Prima!'),
                       ('{n}: {c} cm verse sneeuw. Sehr gut!', '{u}: {w} centimeter verse sneeuw. Sehr gut!')]
    else: k = [('{n}: maar liefst {c} cm! Poedertijd, jawohl!', '{u}: maar liefst {w} centimeter! Poedertijd, jawohl!')]
    t, s = random.choice(k)
    return t.format(n=n, c=cm), s.format(u=u, w=getal(cm))

def main():
    ap = ow_film.argumenten(__doc__)
    ap.add_argument('--data'); ap.add_argument('--dagen', type=int, default=3)
    a = ap.parse_args()
    if a.seed is not None: random.seed(a.seed)
    gebieden = json.load(open(a.data, encoding='utf-8')) if a.data else haal_sneeuw(a.dagen)
    for g in gebieden: g.setdefault('uitspraak', g['naam'])
    nu = datetime.date.today()
    top = max(gebieden, key=lambda g: g['cm'])
    scenes = [dict(tekst=f'Servus, Skifreunde! Hoeveel sneeuw valt er de komende {a.dagen} dagen?',
                   spraak=f'Servus, Skifreunde! Hoeveel sneeuw valt er de komende {getal(a.dagen)} dagen?')]
    for g in gebieden:
        t, s = zin(g)
        scenes.append(dict(tekst=t, spraak=s, kaart=dict(kop=g['naam'], groot=f"{g['cm']} cm", onder=f'verwacht in {a.dagen} dagen')))
    if top['cm'] > 0:
        scenes.append(dict(tekst=f"De meeste sneeuw valt in {top['naam']}. Ski Heil, en Tschüss!",
                           spraak=f"De meeste sneeuw valt in {top['uitspraak']}. Ski Heil, en Tschüss!",
                           kaart=dict(kop='Sneeuwkampioen', groot=top['naam'], onder=f"{top['cm']} cm in {a.dagen} dagen")))
    else:
        scenes.append(dict(tekst='Even geen verse sneeuw, maar skiën kan altijd. Tschüss!'))
    cfg = dict(kicker=f'SNEEUWVERWACHTING · {DAGEN[nu.weekday()]} {nu.day} {MAANDEN[nu.month - 1]}',
               titel='Sneeuw met Onkel Wiener', bron='Open-Meteo',
               paneel=dict(type='bergen', items=[dict(naam=g['naam'], cm=g['cm']) for g in gebieden], eerste_scene=1), scenes=scenes)
    ow_film.maak(cfg, a)

if __name__ == '__main__':
    main()

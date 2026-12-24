"""Schrijft de scènes (s*.json) en film.json van de Planai-film. Alle tijden volgen de woorden van de ingesproken zinnen.

  python bouw.py                 daarna: python ../../animatie-studio/plak.py film.json <uit.mp4>
Een zin kan over meer decors lopen: deel(zin, van_woord, tot_woord) knipt de stem op een pauze tussen twee woorden.
Nieuwe opname met dezelfde tekst? map bij STEM aanpassen en dit bestand opnieuw draaien. stem/ is stem 15 (Jonas), stem-vrolijk/ de stem die Robbert op 24-12-2026 koos.
"""
import json
import os
import subprocess

M = os.path.dirname(os.path.abspath(__file__))
OV = .30                                   # overvloeien tussen twee scènes
STEM = 'stem-vrolijk'                      # map met de 14 opnames (mp3 en woordtijden)
TAG = '@de.ski.schnitzel'
S = []


def woorden(n):
    return json.load(open(f'{M}/{STEM}/{n}.json', encoding='utf-8'))


def plek(n, woord, k=0):
    """Index van het k-de woord dat zo begint."""
    return [i for i, x in enumerate(woorden(n)) if x[2].startswith(woord)][k]


class Deel:
    """Stuk van een zin: stem uitgeknipt van woord a tot woord b (niet meegerekend), in de scène vanaf V seconden."""

    def __init__(s, naam, n, a=None, b=None, V=.35, staart=.35):
        w = woorden(n)
        i, j = (plek(n, *a) if isinstance(a, tuple) else plek(n, a)) if a else 0, (plek(n, *b) if isinstance(b, tuple) else plek(n, b)) if b else len(w)
        begin = 0 if not i else max(w[i - 1][0] + w[i - 1][1], w[i][0] - .12)
        eind = w[-1][0] + w[-1][1] + .25 if j == len(w) else min(w[j][0] - .01, w[j - 1][0] + w[j - 1][1] + .15)
        s.naam, s.V = naam, V
        s.w = [[round(x[0] - begin, 3), x[1], x[2]] for x in w[i:j]]
        L = eind - begin
        os.makedirs(f'{M}/knip', exist_ok=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{begin:.3f}', '-i', f'{M}/{STEM}/{n}.mp3', '-t', f'{L:.3f}', '-ac', '1', '-ar', '48000',
                        '-af', f'afade=t=in:d=0.01,afade=t=out:st={L - .03:.3f}:d=0.03', f'{M}/knip/{naam}.wav'], check=True)
        json.dump(s.w, open(f'{M}/knip/{naam}.json', 'w', encoding='utf-8'), ensure_ascii=False)
        s.duur = round(V + L + staart, 2)

    def t(s, woord, k=0):
        return round([x[0] for x in s.w if x[2].startswith(woord)][k] + s.V, 2)

    def stem(s):
        return dict(bestand=f'knip/{s.naam}.wav', van=s.V, woorden=f'knip/{s.naam}.json')


def sub(d, *delen):
    """(beginwoord of tijd, tekst): elke ondertitel blijft staan tot de volgende begint."""
    T = [d.V - .1 if x is None else (x if isinstance(x, (int, float)) else d.t(*x) if isinstance(x, tuple) else d.t(x)) - .05 for x, _ in delen] + [d.duur]
    return [dict(soort='ondertitel', tekst=y, van=round(max(0, a), 2), tot=round(b, 2)) for (_, y), a, b in zip(delen, T, T[1:])]


def bord(kop, tekst='', van=.15, tag='', tot=None, y=.165, breedte=.84):
    return dict(soort='bord', kop=kop, tekst=tekst, x=.5, y=y, breedte=breedte, touw=True, van=van, **(dict(tag=tag) if tag else {}), **(dict(tot=tot) if tot else {}))


def scene(d, decor, onkel, lagen, voor=(), **extra):
    """onkel: een laag, of een lijst lagen (bv. een andere outfit vanaf een tijdstip)."""
    O = [dict(soort='onkel', **o) for o in (onkel if isinstance(onkel, list) else [onkel])]
    for i, o in enumerate(O):                                       # wie in beeld is, praat
        o['stem'] = d.stem()
    a = decor if isinstance(decor, dict) else dict(naam=decor, zoom=[[0, 1.0], [d.duur, 1.05]])
    s = dict(formaat='reel', duur=d.duur, stijl='jaren50', vloeiend='licht', crf=16, achtergrond=a, lagen=[*voor, *O, *lagen], **extra)
    pad, tekst = f'{M}/{d.naam}.json', json.dumps(s, indent=1, ensure_ascii=False)
    if not os.path.exists(pad) or open(pad, encoding='utf-8').read() != tekst:      # ongewijzigde scènes hoeven niet opnieuw gerenderd
        open(pad, 'w', encoding='utf-8').write(tekst)
    S.append(dict(bestand=f'{d.naam}.json', stem=f'knip/{d.naam}.wav', stem_van=d.V))


DAG = dict(licht=dict(x=.86, y=.30, straal=.8, kleur=[255, 226, 160], schaduw=[.55, .62, .92], diepte=.32, flakker=False, sterkte=.45))
SNEEUW = dict(soort='sneeuw', aantal=70)
SKI = dict(uitrusting='ski')
ZONDER = dict(ski=0)                       # skipak aan, ski's uit


def boom(x=1.03, b=.75, y=.88):
    return dict(soort='voorgrond', naam='denneboom', x=x, y=y, breedte=b, wazig=9, donker=.22)


# ---------- 1 thuis
d = Deel('s01a', '01', None, 'Lange')
scene(d, 'berghut_kachel', dict(x=.40, y=.80, hoogte=.50, houding=[[0, 'zwaai'], [d.t('Heut') - .1, 'armen_wijd'], [d.t('Planai') - .1, 'juich']]),
      [bord('Onkel Wiener op de Planai', 'een dagje skiën langs de mooiste hutten', van=0), *sub(d, (None, 'Servus!'), ('Heut', 'Vandaag naar de Planai!'))],
      voor=[dict(soort='vuurgloed', x=.535, y=.585, straal=.09, sterkte=.6)], licht=dict(x=.545, y=.6, straal=.6))
d = Deel('s01b', '01', 'Lange', V=.2)
h = d.t('Helm') - .05
O = dict(x=.42, y=.80, hoogte=.50)
scene(d, 'slaapkamer', [dict(O, tot=h, houding=[[0, 'trots'], [d.t('Skischuhe') - .1, 'vertel']]),
                        dict(O, van=h, **SKI, houding=[[0, dict(basis='juich', pos=[0, 0, .12])], [h + .45, dict(basis='sta')], [d.t('Schnitzel') - .1, 'schnitzel'], [d.t('Nur') - .1, 'geheim']])],
      sub(d, (None, 'Lange onderbroek,'), ('Skischuhe', 'skischoenen,'), ('Helm', 'helm...'), ('und', 'en de schnitzel in mijn zak.'), ('Nur', '(Alleen voor noodgevallen.)')),
      licht=dict(x=.70, y=.36, straal=.85, diepte=.4, sterkte=.45, flakker=False))
# ---------- 2 gondel
d = Deel('s02a', '02', None, 'und')
scene(d, dict(naam='planai_dalstation', zoom=[[0, 1.18], [d.duur, 1.0]], x=.5, y=.6),
      dict(x=.30, y=.85, hoogte=.40, **SKI, houding=[[0, dict(basis='sta')], [d.t('Schladming') - .1, 'armen_wijd'], [d.t('Zehner') - .1, 'wijs_rechts']]),
      [bord('Planaibahn', 'Schladming · 10-persoonsgondel', van=.4), SNEEUW, *sub(d, (None, 'In Schladming stap ik in de 10-persoonsgondel,'))], **DAG)
d = Deel('s02b', '02', 'und', V=.2)
e = d.duur
Y = lambda y: [[0, y + .10], [e * .55, y], [e, y - .015]]
scene(d, dict(naam='bergtop', zoom=1.35, x=[[0, .40], [e, .60]], y=[[0, .62], [e, .40]]),
      dict(x=.5, y=Y(.855), hoogte=.42, **SKI, schaduw=False, houding=[[0, 'armen_wijd'], [d.t('von') - .1, 'vertel'], [d.t('achtzehn') - .1, dict(basis='schrik')], [d.t('Mein') - .1, dict(basis='verliefd')]]),
      [dict(soort='ding', naam='planai_cabine', x=.5, y=Y(.545), breedte=.80, belicht=False), bord('Omhoog!', '750 → 1826 meter', van=d.t('von') - .1),
       *sub(d, (None, 'en hup, omhoog:'), ('von', 'van 750 naar ruim 1800 meter!'), ('Mein', '(Mijn buik komt iets later aan.)'))])
# ---------- 3 Schladminger Hütte
d = Deel('s03', '03')
q = d.t('Soll') - .15
scene(d, dict(naam='planai_schladminger', x=.5, y=.6),
      [dict(x=.80, y=.86, hoogte=.36, **SKI, tot=d.t('Na'), houding=[[0, dict(basis='sta')], [d.t('Schladminger') - .1, 'wijs_links'], [d.t('Apfel') - .1, 'verliefd'], [q, 'denk']]),
       dict(x=.80, y=.86, hoogte=.36, **SKI, van=d.t('Na'), houding=[[0, dict(basis='armen_wijd', L=[.40, -.34, 1.10], R=[-.34, -.06, .97])], [d.t('aber') - .1, dict(basis='armen_wijd', L=[.40, -.34, 1.10], R=[-.34, -.06, .97], knip=[1, 0], mond=[0, .5, .3])]],
            vast=dict(naam='strudel', hand='L', breedte=.36, anker=[.5, .75]))],
      [bord('Schladminger Hütte', '1830 m · naast het bergstation', van=d.t('Schladminger') - .1, tag='@schlahue', tot=q), SNEEUW,
       *sub(d, (None, 'Meteen naast het bergstation staat de Schladminger Hütte,'), ('mit', 'met huisgemaakte apfelstrudel.'), ('Soll', 'Zal ik?'), ('Na', 'Nou goed...'), ('aber', 'maar heel even!'))],
      shots=[dict(van=0, zoom=1., naar=1.05, tot=q), dict(van=q, zoom=1.5, x=.70, y=.60, naar=1.56, tot=d.duur)], **DAG)
# ---------- 4 Schafalm
d = Deel('s04', '04')
q = d.t('Und') - .15
scene(d, dict(naam='planai_schafalm', x=.5, y=.6),
      dict(x=.80, y=.86, hoogte=.36, **SKI, houding=[[0, dict(basis='sta')], [d.t('wartet') - .1, 'wijs_links'], [d.t('gebaut') - .1, 'vertel'], [q, 'denk'], [d.t('Net') - .1, 'schouders'], [d.t('sondern') - .1, dict(basis='armen_wijd', mond=[0, 1, 0])]]),
      [bord('Schafalm', 'open sinds 2003', van=d.t('Schafalm') - .1, tag='@schafalmplanai', tot=q), SNEEUW,
       *sub(d, (None, 'Een paar bochten lager wacht de Schafalm,'), ('gebaut', 'gebouwd van het hout van oude stallen.'), ('Und', 'En wat roepen ze daar?'), ('Net', '"Niet boe, maar bèèè!"'))],
      shots=[dict(van=0, zoom=1., naar=1.05, tot=q), dict(van=q, zoom=1.6, x=.32, y=.66, naar=1.66, tot=d.t('Net') - .1), dict(van=d.t('Net') - .1, zoom=1.42, x=.65, y=.62, naar=1.48, tot=d.duur)], **DAG)
# ---------- 5 Onkel Willy
d = Deel('s05a', '05', None, 'neunzehn', staart=.12)
scene(d, dict(naam='planai_willy', zoom=[[0, 1.12], [d.duur, 1.0]], x=.5, y=.6),
      dict(x=.80, y=.86, hoogte=.36, **SKI, houding=[[0, dict(basis='sta')], [d.t('besucht') - .1, 'armen_wijd'], [d.t('Onkel', 2) - .1, 'wijs_links']]),
      [bord("Onkel Willy's Hütte", '', van=d.t('Onkel', 2) - .1, tag='@onkelwillyshuette_owh'), SNEEUW, *sub(d, (None, 'En nu gaat een oom op bezoek bij een oom!'), (('Onkel', 2), 'Onkel Willy wilde'))], **DAG)
d = Deel('s05b', '05', 'neunzehn', 'Im', V=.2, staart=.25)
scene(d, dict(naam='planai_iglo', zoom=[[0, 1.0], [d.duur, 1.08]], x=.45, y=.62),
      dict(x=.80, y=.86, hoogte=.36, **SKI, houding=[[0, 'vertel'], [d.t('aber') - .1, 'schouders'], [d.t('Also') - .1, 'geheim'], [d.t('Iglu') - .15, 'juich'], [d.t('Schneebar') - .1, 'wijs_links']]),
      [bord('1966', 'eerst een iglo met sneeuwbar', van=d.t('Iglu') - .1), dict(soort='sneeuw', aantal=260),
       *sub(d, (None, 'in 1966 een hut bouwen,'), ('aber', 'maar de sneeuw was sneller.'), ('Also', 'Dus bouwde hij...'), ('Iglu', 'een iglo, met sneeuwbar!'))], **DAG)
d = Deel('s05c', '05', 'Im', V=.2)
scene(d, dict(naam='planai_willy', zoom=[[0, 1.0], [d.duur, 1.06]], x=.5, y=.6),
      dict(x=.80, y=.86, hoogte=.36, **SKI, houding=[[0, 'vertel'], [d.t('dann') - .1, 'trots']]),
      [SNEEUW, *sub(d, (None, 'De zomer erna stond de hut er.'))], **DAG)


# ---------- skiën
def bochten(d, x0=.62, h0=.10, h1=.46, y0=.47, y1=.86, tot=None, slag=.13, stap=.85, stop=None, einde=()):
    """Slalom naar de kijker toe: steeds groter, van links naar rechts leunend. stop: tijdstip waarop hij stilstaat."""
    tot = tot or d.duur
    X, Yy, H, K, t, i = [], [], [], [], 0., 0
    while True:
        u = min(1, t / tot)
        v = u ** 1.6
        s = 1 if i % 2 else -1
        X.append([round(t, 2), round(.5 + (x0 - .5) * (1 - u) + s * slag * (.25 + .75 * v) * (0 if u == 1 else 1), 3)])
        Yy.append([round(t, 2), round(y0 + (y1 - y0) * v, 3)])
        H.append([round(t, 2), round(h0 + (h1 - h0) * v, 3)])
        if u == 1:
            break
        K.append([round(t, 2), dict(basis='ski_daal', draai=-42 * s, kantel=9 * s)])
        t, i = min(tot, t + stap), i + 1
    return dict(x=X, y=Yy, hoogte=H, houding=K + [[round(tot - .1, 2), 'ski_juich'], *einde], **SKI)


d = Deel('s06', '06', V=.3)
q = d.t('Aus') - .1
scene(d, 'planai_piste7', bochten(d, x0=.47, tot=q + 1.2, einde=[[q + 2.0, 'ski_sta']]),
      [bord('Piste 7', 'Märchenwieseabfahrt', van=d.t('Piste') - .1), SNEEUW, *sub(d, (None, 'Genoeg gezeten!'), ('Piste', 'Piste 7, de Märchenwieseabfahrt.'), ('Aus', 'Aan de kant, de oom komt eraan!'))], **DAG)
# ---------- 7 Märchenwiesenhütte
d = Deel('s07', '07')
q = d.t('Die') - .15
scene(d, dict(naam='planai_maerchenwiese', x=.5, y=.6),
      dict(x=.80, y=.86, hoogte=.36, **SKI, houding=[[0, dict(basis='sta')], [d.t('Märchen') - .1, 'wijs_links'], [d.t('und') - .1, 'verliefd'], [d.t('Gutes') - .1, 'armen_wijd'], [q, 'geheim']]),
      [bord('Märchenwiesenhütte', 'van de familie Keinprecht, bij het kinderland', van=d.t('Märchen') - .1, tot=q), SNEEUW,
       *sub(d, (None, 'Daar staat de Märchenwiesenhütte, vlak bij het kinderland,'), ('und', 'en op tafel komt lekkers van de eigen boerderij.'), ('Die', '(De kinderen skiën trouwens sneller dan ik.)'))],
      shots=[dict(van=0, zoom=1., naar=1.05, tot=q), dict(van=q, zoom=1.5, x=.665, y=.62, naar=1.56, tot=d.duur)], **DAG)
# ---------- 8 top, piste 8, Weitmoosalm
d = Deel('s08a', '08', None, 'und', staart=.25)
scene(d, dict(naam='bergtop', zoom=[[0, 1.15], [d.duur, 1.0]], x=.5, y=.5),
      dict(x=.42, y=.83, hoogte=.42, **SKI, houding=[[0, 'ski_sta'], [d.t('Gipfel') - .1, 'ski_juich'], [d.t('Meter') + .3, 'ski_sta']]),
      [bord('Märchenwiesebahn', 'naar de top op 1900 meter', van=.2), SNEEUW, boom(), *sub(d, (None, 'Met de Märchenwiesebahn naar de top, 1900 meter,'))], **DAG)
d = Deel('s08b', '08', 'und', 'zur', V=.15, staart=.2)
scene(d, 'planai_piste8', bochten(d, x0=.56, h0=.13, stap=.75), [bord('Piste 8', 'Weitmoosabfahrt', van=.4), SNEEUW, *sub(d, (None, 'en dan over piste 8, de Weitmoosabfahrt,'))], **DAG)
d = Deel('s08c', '08', 'zur', V=.15)
scene(d, dict(naam='planai_weitmoos', zoom=[[0, 1.0], [d.duur, 1.08]], x=.42, y=.6),
      dict(x=.80, y=.86, hoogte=.36, **SKI, houding=[[0, dict(basis='sta')], [d.t('Weitmoos') - .1, 'wijs_links'], [d.t('Da') - .1, 'verliefd'], [d.t('schaut') - .1, 'vertel'], [d.t('Dachstein') - .1, 'armen_wijd']]),
      [bord('Weitmoosalm', 'wintertuin met zicht op de Dachstein', van=d.t('Weitmoos') - .1), SNEEUW,
       *sub(d, (None, 'naar de Weitmoosalm.'), ('Da', 'Daar zit je warm in de wintertuin'), ('und', 'met zicht op de Dachstein.'))], **DAG)
# ---------- 9 piste 3, Wieslechalm
d = Deel('s09a', '09', None, 'zur', staart=.2)
scene(d, 'planai_piste3', bochten(d, x0=.47, h0=.13, stap=.7), [bord('Piste 3', 'Streicherabfahrt', van=.3), SNEEUW, *sub(d, (None, 'Piste 3, de Streicherabfahrt, brengt me'))], **DAG)
d = Deel('s09b', '09', 'zur', V=.15)
q, z = d.t('Und') - .15, d.t('Ennstaler') - .1
scene(d, dict(naam='planai_wieslech', x=.5, y=.6),
      [dict(x=.80, y=.86, hoogte=.36, **SKI, tot=z, houding=[[0, dict(basis='sta')], [d.t('Wieslech') - .1, 'wijs_links'], [d.t('Familie') - .1, 'vertel'], [q, 'denk']]),
       dict(x=.80, y=.86, hoogte=.36, **SKI, van=z, houding=[[0, dict(basis='armen_wijd', L=[.40, -.34, 1.10], R=[-.34, -.06, .97])], [d.t('Na') - .1, dict(basis='armen_wijd', L=[.40, -.34, 1.10], R=[-.34, -.06, .97], verr=0, mond=[.3, .2, 0])], [d.t('ganz') - .1, dict(basis='armen_wijd', L=[.40, -.34, 1.10], R=[-.34, -.06, .97], knip=[1, 0])]],
            vast=dict(naam='planai_kasnockerl', hand='L', breedte=.36, anker=[.5, .75]))],
      [bord('Wieslechalm', '1300 m · familie Schwarzkogler', van=d.t('Wieslech') - .1, tot=q), SNEEUW,
       *sub(d, (None, 'naar de Wieslechalm van de familie Schwarzkogler.'), ('Und', 'En wat staat daar op de kaart?'), ('Ennstaler', 'Ennstaler Kasnockerl, noedeltjes met kaas!'), ('Na', 'Nou goed...'), ('ganz', 'heel, heel even.'))],
      shots=[dict(van=0, zoom=1., naar=1.05, tot=q), dict(van=q, zoom=1.5, x=.70, y=.60, naar=1.56, tot=d.duur)], **DAG)
# ---------- 10 Fastenberg 6er, WM-piste
d = Deel('s10a', '10', None, 'und', staart=.15)
e = d.duur
scene(d, dict(naam='bergtop', zoom=1.3, x=[[0, .42], [e, .58]], y=[[0, .60], [e, .44]]),
      dict(x=[[0, .40], [e, .52]], y=[[0, .83], [e, .77]], hoogte=.40, **SKI, schaduw=False, houding=[[0, dict(basis='ski_sta')], [d.t('einmal') - .1, dict(basis='ski_sta', mond=[0, 1, 0], verr=1)]]),
      [bord('Fastenberg 6er', 'nog één keer omhoog', van=.25), SNEEUW, *sub(d, (None, 'Met de Fastenberg 6er nog één keer omhoog,'))],
      voor=[dict(soort='ding', naam='planai_stoel', x=[[0, .40], [e, .52]], y=[[0, .60], [e, .54]], breedte=1.05, belicht=False)])
d = Deel('s10b', '10', 'und', 'Da', V=.15, staart=.2)
scene(d, 'planai_piste1', dict(x=.40, y=.85, hoogte=.42, **SKI, houding=[[0, 'ski_sta'], [d.t('Einser') - .1, dict(basis='ski_sta', verr=1, mond=[0, .8, .2])], [d.t('Herren') - .1, 'ski_juich']]),
      [bord('Piste 1', 'WM Herrenstrecke', van=d.t('Einser') - .1), SNEEUW, *sub(d, (None, 'en nu piste 1, de WM Herrenstrecke.'))], **DAG)
d = Deel('s10c', '10', 'Da', V=.15)
q = d.t('I') - .15
scene(d, 'planai_piste1', bochten(d, x0=.44, h0=.13, h1=.48, tot=q, stap=.62, einde=[[q + .5, dict(basis='ski_sta', knip=[1, 0], hoofd=[0, 6, 0])]]),
      [bord('WK 2013', 'hier ging het om goud', van=d.t('zwei') - .1, tot=q), SNEEUW, *sub(d, (None, 'Daar ging het in 2013 om goud...'), ('und', 'en vandaag om mij!'), ('I', '(Ik ga wel iets langzamer.)'))], **DAG)
# ---------- 11 Kessler Alm
d = Deel('s11', '11')
q = d.t('Und') - .15
scene(d, dict(naam='planai_kessler', x=.5, y=.6),
      dict(x=.80, y=.86, hoogte=.36, **SKI, houding=[[0, dict(basis='sta')], [d.t('Kessler') - .1, 'wijs_links'], [d.t('mit') - .1, 'verliefd'], [q, 'vertel'], [d.t('alle') - .1, 'armen_wijd']]),
      [bord('Kessler Alm', 'bij het middenstation', van=d.t('Kessler') - .1, tag='@kessleralm', tot=q),
       bord('En nog meer hutten', "Lärchkogelhütte · Quellbodenhütte · Da Sepp · Rindi's Platzl · Mitterhausalm · Berggasthof Jager · Planaihof", van=q + .1, y=.20, breedte=.90), SNEEUW,
       *sub(d, (None, 'Bij het middenstation ligt de Kessler Alm,'), ('mit', 'met grote ramen richting de Dachstein.'), ('Und', 'En dat zijn nog lang niet alle hutten op de Planai!'))], **DAG)
# ---------- 12 Zielhang
NACHT = lambda x, y, r=.8, k=(205, 218, 255), s=.3: dict(licht=dict(x=x, y=y, straal=r, kleur=list(k), sterkte=s, diepte=.3, flakker=False))
d = Deel('s12a', '12', None, 'I')
scene(d, dict(naam='planai_zielhang', zoom=[[0, 1.12], [d.duur, 1.0]], x=.5, y=.5),
      dict(x=.36, y=.86, hoogte=.40, **SKI, houding=[[0, dict(basis='ski_sta', kijk=[.6, .8])], [d.t('Zielhang') - .1, dict(basis='schrik', ski=1)], [d.t('sechs') - .1, 'ski_sta'], [d.t('Besten') - .1, dict(basis='ski_juich')], [d.t('Welt') + .2, 'ski_sta']]),
      [bord('The Nightrace', '26 en 27 januari 2027 · Zielhang', van=d.t('sechs') - .1), dict(soort='sneeuw', aantal=140),
       *sub(d, (None, 'En dan sta je boven aan de Zielhang...'), ('Am', 'Op 26 en 27 januari rijden hier de besten van de wereld,'), ('beim', 'bij de Nightrace.'))], nacht=dict(ramen_vanaf=.44), **NACHT(.52, .60, .36))
d = Deel('s12b', '12', 'I', V=.15)
e = d.duur
scene(d, dict(naam='planai_zielhang', zoom=1.12, x=.5, y=.62),
      dict(x=[[0, .34], [e * .45, .70], [e, .42]], y=[[0, .86], [e * .45, .74], [e, .665]], hoogte=[[0, .40], [e * .45, .27], [e, .14]], **SKI,
           houding=[[0, dict(basis='ski_daal', draai=62, kantel=-7)], [e * .45, dict(basis='ski_daal', draai=-62, kantel=9)]]),
      [dict(soort='sneeuw', aantal=140), *sub(d, (None, '(Ik maak liever een grote bocht.)'))], nacht=dict(ramen_vanaf=.44), **NACHT(.52, .60, .36))
# ---------- 13 Hohenhaus Tenne
d = Deel('s13', '13')
a, b = d.t('Helm') + .35, d.t('Ski') - .1
plaats = dict(x=.74, y=.865, hoogte=.37)
scene(d, dict(naam='planai_tenne', zoom=[[0, 1.14], [2.5, 1.0], [d.duur, 1.06]], x=.45, y=.55),
      [dict(plaats, **SKI, tot=a, houding=[[0, 'ski_juich'], [d.t('Und') - .1, 'ski_sta'], [d.t('Hohen') - .1, dict(basis='wijs_links', ski=1)], [d.t('Stock') - .1, dict(basis='ski_juich')], [b, 'sta']]),
       dict(plaats, van=a, houding=[[0, dict(basis='juich', pos=[0, 0, .10])], [a + .45, 'sta'], [d.t('aber') - .1, 'geheim'], [d.t('ganz') - .1, 'knipoog']])],
      [bord('Hohenhaus Tenne', '5 verdiepingen après-ski in Schladming', van=d.t('Hohen') - .1, tag='@hotenne_schladming'), dict(soort='sneeuw', aantal=150),
       *sub(d, (None, 'Gelukt!'), ('Und', 'En meteen beneden in het stadion staat de Hohenhaus Tenne,'), ('fünf', 'vijf verdiepingen après-ski!'), (('Ski', 0), "Ski's uit, helm af, hoed op..."), ('aber', 'maar echt heel even!'))],
      nacht=dict(ramen_vanaf=.30), **NACHT(.40, .62, .6, (255, 214, 150), .22))
# ---------- 14 binnen
d = Deel('s14', '14', staart=2.4)
D = [[round(.30 * i, 2), dict(basis='dans', draai=14 * (1 if i % 2 else -1), kantel=5 * (1 if i % 2 else -1),
                             L=[.50, -.22, 1.36 if i % 2 else 1.12], R=[-.50, -.22, 1.12 if i % 2 else 1.36], pos=[0, 0, .08 if i % 2 else .02])] for i in range(int((d.t('Schnitzel') - .2) / .30))]
q = d.t('Und', 1) - .15 if len([1 for x in d.w if x[2].startswith('Und')]) > 1 else d.t('welcher') - .3
p = d.t('Pfiat') - .1
scene(d, dict(naam='planai_tenne_binnen', x=.5, y=.55), dict(x=.5, y=.83, hoogte=.47, houding=[*D, [d.t('Schnitzel') - .15, 'schouders'], [q, 'vertel'], [d.t('Schreib') - .1, 'wijs_rechts'], [p, 'zwaai']]),
      [bord('Bij welke hut blijf jij zitten?', 'Schrijf het in de reacties', van=q, tot=p), bord('Tschüss!', TAG, van=p + .05, breedte=.74),
       *sub(d, (None, 'Nou ja, kort was het niet.'), ('Und', 'En de schnitzel is ook op.'), (q + .1, 'En bij welke hut blijf jij zitten?'), ('Schreib', 'Schrijf het in de reacties!'), ('Pfiat', 'Het ga jullie goed, en tschüss!'))],
      shots=[dict(van=0, zoom=1.), dict(van=d.t('Schnitzel') - .4, zoom=1.35, x=.5, y=.52, naar=1.4, tot=q), dict(van=q, zoom=1., naar=1.05, tot=d.duur)],
      licht=dict(x=.5, y=.42, straal=.85, kleur=[255, 150, 90], diepte=.4, sterkte=.5))
t, B = 0, {}
for s in S:
    q = json.load(open(f"{M}/{s['bestand']}", encoding='utf-8'))
    B[s['bestand'][:-5]] = round(t, 2)
    print(s['bestand'], q['duur'], 'begint op', round(t, 2))
    t += q['duur'] - OV
print('samen', round(t + OV, 1))
# Robberts eigen muziek: "Auf die Planai" onderweg en op de wedstrijdpiste, een rustig nummer bij de hutten, après-ski in de Tenne
lied = lambda naam, van, tot, v=.17, uit=1.6: dict(bestand=f'../../muziek/{naam}.mp3', volume=v, van=van, tot=tot, invloeien=.4 if not van else 1.2, uitvloeien=uit)
muziek = [lied('auf-die-planai', 0, B['s07'] + 1), lied('almhuettn-liacht', B['s07'], B['s10a'] + 1), lied('auf-die-planai', B['s10a'], B['s13'] + 5.2),
          lied('apres-ski-jawoi', B['s13'] + 3.8, round(t + OV, 2), .20, 2.2)]
json.dump(dict(scenes=S, overgang=OV, muziek=muziek, wind=[[B['s12a'], B['s13'] + .5, .30]]), open(f'{M}/film.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)

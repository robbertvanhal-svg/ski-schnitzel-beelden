"""Onkel Wiener kijkt naar valpartijen en reageert na elke val. Schrijft r0..r8.json (opening, 7 reacties, slot) en kijk.json (hij kijkt mee, voor de hoek van het beeld).
De echte beelden horen niet in deze openbare repo; monteer.py zet ze ertussen.

  python bouw.py ; per scene: python ../../animatie-studio/maak.py r1.json r1.mp4 ; python monteer.py opname.mp4 uit.mp4"""
import json
import os
import wave

M = os.path.dirname(os.path.abspath(__file__))
LACH, OPEN, OO = [0, .1, .9], [0, 1, .3], [1, .2, 0]
RUST = dict(L=[.34, -.22, 1.0], R=[-.34, -.22, 1.0])
BUIK = dict(L=[.20, -.34, .98], R=[-.20, -.34, .94])
WANG = dict(L=[.24, -.36, 1.16], R=[-.24, -.36, 1.16])
WIJD = dict(L=[.46, -.32, 1.08], R=[-.46, -.32, 1.08])

# naam: (ondertitels met deel van de zin, houdingen, acties, camera)
S = {
    0: ([(0, 'Hallo allemaal!'), (.29, 'Vandaag kijken we naar valpartijen.'), (.66, 'Eens zien wie er omvalt!')],
        [(0, dict(WIJD, mond=LACH, knip=.3)), (.29, dict(RUST, mond=LACH)), (.66, dict(WANG, mond=LACH, verr=.8, hoofd=[-4, 6, 0]))], [('knik', .05, .7)], (1.18, .55)),
    1: ([(0, 'Hahaha! Strike!'), (.63, 'Alle ski\'s om!')],
        [(0, dict(BUIK, mond=OPEN, knip=.8, hoofd=[-12, 5, 0], romp=[-5, 0, 0])), (.63, dict(WIJD, mond=LACH, verr=.8))], [('lach', 0, 1.3)], (1.75, .47)),
    2: ([(0, 'O jee, o jee!'), (.37, 'Die strooit al zijn spullen\nover de berg!')],
        [(0, dict(WANG, mond=OO, verr=1, frons=-1)), (.37, dict(WIJD, mond=LACH, verr=.6, hoofd=[0, 6, 0]))], [('schud', .05, .8)], (1.75, .47)),
    3: ([(0, 'Nou zeg!'), (.40, 'Wat doen die twee daarboven?')],
        [(0, dict(WIJD, mond=OO, verr=1, hoofd=[-7, 0, 0], rek=1.03)), (.40, dict(RUST, L=[.15, -.36, 1.27], wL=1, mond=[.2, 0, 0], verr=.6, kijk=[-.5, 1], hoofd=[-7, 7, 8]))], [], (1.75, .47)),
    4: ([(0, 'Hahahaha!'), (.29, 'Kijk wat daar groeit:'), (.63, 'twee benen in de sneeuw!')],
        [(0, dict(BUIK, mond=OPEN, knip=1, hoofd=[-15, -6, 0], romp=[-8, 0, 0])), (.29, dict(WIJD, mond=OPEN, verr=.7)), (.63, dict(BUIK, mond=OPEN, knip=.9, hoofd=[-10, 7, 0]))], [('lach', 0, 1.4), ('lach', .63, 1.5)], (1.9, .46)),
    5: ([(0, 'Goeie genade!'), (.22, 'Mijn hart staat stil!'), (.70, 'Hopelijk is er niets gebeurd.')],
        [(0, dict(WANG, mond=OO, verr=1, frons=-1, rek=1.05, hoedop=.08, hoofd=[-6, 0, 0])), (.70, dict(L=[.10, -.38, 1.10], R=[-.08, -.38, 1.06], mond=[.3, .1, 0], verr=.3, frons=-1, hoofd=[4, 6, 0]))], [], (1.9, .46)),
    6: ([(0, 'Hahaha!'), (.27, 'De lift laat hem\ngewoon niet meer los!')],
        [(0, dict(BUIK, mond=OPEN, knip=.9, hoofd=[-10, -5, 0])), (.27, dict(WIJD, mond=LACH, verr=.8, hoofd=[0, 6, 0]))], [('lach', 0, 1.2)], (1.75, .47)),
    7: ([(0, 'Hahahaha!'), (.18, 'Er valt er één,\nen iedereen valt mee!'), (.66, 'Net als domino!')],
        [(0, dict(BUIK, mond=OPEN, knip=1, hoofd=[-16, 6, 0], romp=[-9, 0, 0])), (.18, dict(WIJD, mond=OPEN, verr=.8)), (.66, dict(BUIK, mond=OPEN, knip=1, hoofd=[-13, -7, 0], romp=[-6, 0, 0]))], [('lach', 0, 1.5), ('lach', .66, 1.4)], (1.95, .455)),
    8: ([(0, 'En ik?'), (.34, 'Ik val nooit om!'), (.76, 'Tschüss!')],
        [(0, dict(RUST, mond=LACH, verr=.6)), (.34, dict(BUIK, L=[.20, -.32, 1.12], R=[-.20, -.32, 1.12], mond=LACH, knip=.5, hoofd=[-8, 0, 0], romp=[-5, 0, 0])), (.76, dict(WIJD, mond=LACH, knip=[1, 0], hoofd=[0, 7, 0]))], [('knik', .78, .7)], (1.35, .52)),
}
AANLOOP, NA = .22, .55


def duur(n):
    with wave.open(f'{M}/stem/r{n}.wav') as f:
        return f.getnframes() / f.getframerate()


def schrijf(naam, d, onkel, tekst=(), zoom=1.75, y=.47, extra=()):
    spec = dict(formaat='reel', duur=round(d, 2), stijl='jaren50', vloeiend=True, crf=14, maat=False,
                achtergrond=dict(naam='skihut_binnen', zoom=1.15, x=.5, y=.5), licht=dict(x=.62, y=.30, straal=.9, kleur=[255, 200, 125], diepte=.3, sterkte=.4),
                shots=[dict(van=0, zoom=zoom, x=.5, y=y)],
                lagen=[dict(soort='onkel', x=.5, y=.93, hoogte=.62, **onkel), *extra,
                       *[dict(soort='ondertitel', tekst=t, van=round(a, 2), tot=round(b, 2), y=.82) for a, b, t in tekst]])
    json.dump(spec, open(f'{M}/{naam}.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)


def reacties(S, bord='kijkt naar skivallen'):
    for n, (nl, houd, act, (zoom, y)) in S.items():
        s = duur(n)
        d = AANLOOP + s + (NA if n < max(S) else 1.1)
        t = lambda f: AANLOOP + f * s
        tekst = [(t(f) - .05, t(nl[i + 1][0]) - .05 if i + 1 < len(nl) else d, x) for i, (f, x) in enumerate(nl)]
        schrijf(f'r{n}', d, dict(houding=[[round(max(0, t(f) - .12), 2) if f else 0, h] for f, h in houd], beweging=dict(zaad=20 + n, acties=[[round(t(f), 2), a, k] for a, f, k in act]),
                                 stem=[dict(bestand=f'stem/r{n}.wav', van=AANLOOP)]), tekst, zoom, y,
                [dict(soort='bord', kop='Onkel Wiener', tekst=bord, x=.5, y=.14, breedte=.8, touw=True)] if n == 0 else ())


if __name__ == '__main__':
    reacties(S)
    kijk = [(0, dict(RUST, kijk=[-.7, .5], hoofd=[-3, 0, -10], mond=[0, .1, .5])), (1.6, dict(RUST, kijk=[-.7, .5], hoofd=[-1, 7, -8], mond=[.3, .2, 0], verr=.7)), (3.2, dict(WANG, kijk=[-.7, .5], hoofd=[2, 4, -10], mond=[.7, .1, 0], verr=1)), (4.8, dict(RUST, kijk=[-.7, .5], hoofd=[-4, -4, -9], mond=[0, .4, .7], verr=.5))]
    schrijf('kijk', 6., dict(houding=[[a, h] for a, h in kijk], beweging=dict(zaad=41)), zoom=1.9, y=.42)

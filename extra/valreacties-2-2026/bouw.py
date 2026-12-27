"""Tweede film waarin Onkel Wiener naar valpartijen kijkt. Zelfde opzet als ../valreacties-2026 (bouw.py en monteer.py daar doen het werk), maar met beelden in de breedte:
de val staat bovenaan, Onkel kijkt er de hele tijd onder mee.

  python bouw.py ; per scene: python ../../animatie-studio/maak.py r1.json uit/r1.mp4 ; python monteer.py opname.mp4 uit.mp4 [muziek.mp3]"""
import os
import sys

M = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(M, '..', 'valreacties-2026'))
import importlib.util
_s = importlib.util.spec_from_file_location('basisbouw', os.path.join(M, '..', 'valreacties-2026', 'bouw.py'))
B = importlib.util.module_from_spec(_s)
_s.loader.exec_module(B)
B.M = M
LACH, OPEN, OO, RUST, BUIK, WANG, WIJD = B.LACH, B.OPEN, B.OO, B.RUST, B.BUIK, B.WANG, B.WIJD
GIER = dict(BUIK, mond=OPEN, knip=1, hoofd=[-16, 6, 0], romp=[-9, 0, 0])

# begin van elk deel als stuk van de zin; de woordtijden komen uit de opname van de stem
S = {
    0: ([(0, 'Hallo allemaal!'), (.36, 'Vandaag nieuwe valpartijen,'), (.80, 'nog wilder!')],
        [(0, dict(WIJD, mond=LACH, knip=.3)), (.36, dict(RUST, mond=LACH, verr=.4)), (.80, dict(WANG, mond=OPEN, verr=1, hoofd=[-4, 6, 0]))], [('knik', .05, .7)], (1.18, .55)),
    1: ([(0, 'Hahaha!'), (.26, 'De tafel was net gedekt!'), (.76, 'Nu is hij kapot!')],
        [(0, dict(BUIK, mond=OPEN, knip=.8, hoofd=[-12, 5, 0], romp=[-5, 0, 0])), (.26, dict(WIJD, mond=LACH, verr=.7)), (.76, dict(BUIK, mond=OPEN, knip=.9, hoofd=[-10, -6, 0]))], [('lach', 0, 1.2), ('lach', .76, 1.2)], (1.75, .47)),
    2: ([(0, 'Hahaha! Hij vliegt!'), (.44, 'En de ski\'s blijven thuis!')],
        [(0, dict(BUIK, mond=OPEN, knip=.9, hoofd=[-14, -6, 0], romp=[-7, 0, 0])), (.44, dict(WIJD, mond=LACH, verr=.9, hoofd=[0, 6, 0]))], [('lach', 0, 1.3)], (1.75, .47)),
    3: ([(0, 'Nou zeg!'), (.44, 'Zo leer je nieuwe\nvrienden kennen!')],
        [(0, dict(WANG, mond=OO, verr=1, rek=1.03, hoofd=[-6, 0, 0])), (.44, dict(RUST, L=[.10, -.38, 1.10], R=[-.08, -.38, 1.06], mond=LACH, knip=[1, 0], hoofd=[0, 7, 0]))], [], (1.8, .465)),
    4: ([(0, 'O jee, o jee!'), (.35, 'En hij kijkt alsof\ner niets gebeurd is!')],
        [(0, dict(WANG, mond=OO, verr=1, frons=-1)), (.35, dict(WIJD, mond=[.2, .1, 0], verr=.9, kijk=[.8, .3], hoofd=[-5, 8, 8]))], [('schud', .05, .8)], (1.75, .47)),
    5: ([(0, 'Hahahaha!'), (.28, 'Eerst skiën, dan zwemmen!'), (.76, 'Alles inbegrepen!')],
        [(0, GIER), (.28, dict(WIJD, mond=OPEN, verr=.7)), (.76, dict(BUIK, mond=OPEN, knip=.9, hoofd=[-11, -7, 0]))], [('lach', 0, 1.5), ('lach', .76, 1.2)], (1.9, .46)),
    6: ([(0, 'Goal! Goal! Goal!'), (.53, 'Eén nul voor het net!')],
        [(0, dict(WANG, mond=OPEN, verr=1, rek=1.05, hoedop=.08, hoofd=[-8, 0, 0])), (.53, dict(BUIK, mond=LACH, knip=.6, hoofd=[-6, 6, 0]))], [('lach', .1, 1.2)], (1.9, .46)),
    7: ([(0, 'Hahahaha!'), (.22, 'De ski\'s staan nog boven,'), (.61, 'en hij is al in het dal!')],
        [(0, GIER), (.22, dict(WIJD, mond=OPEN, verr=.8)), (.61, dict(GIER, hoofd=[-13, -7, 0]))], [('lach', 0, 1.6), ('lach', .62, 1.6)], (1.95, .455)),
    8: ([(0, 'En ik?'), (.32, 'Ik blijf lekker in de hut!'), (.84, 'Tschüss!')],
        [(0, dict(RUST, mond=LACH, verr=.6)), (.32, dict(BUIK, mond=LACH, knip=.5, hoofd=[-8, 0, 0], romp=[-5, 0, 0])), (.84, dict(WIJD, mond=LACH, knip=[1, 0], hoofd=[0, 7, 0]))], [('knik', .86, .7)], (1.35, .52)),
}

if __name__ == '__main__':
    O = dict(kijk=[0, 1])                                              # hij kijkt omhoog, naar de val boven hem
    kijk = [(0, dict(RUST, **O, hoofd=[-9, 0, 0], mond=[0, .1, .7])), (1.7, dict(RUST, **O, hoofd=[-7, 6, 5], mond=[.3, .2, 0], verr=.7)), (3.2, dict(WANG, **O, hoofd=[-6, -4, -5], mond=[.8, .1, 0], verr=1)),
            (4.8, dict(BUIK, **O, hoofd=[-10, 5, 0], mond=OPEN, knip=.6)), (6.4, dict(RUST, **O, hoofd=[-8, -6, 4], mond=LACH, verr=.4))]
    B.schrijf('kijk', 8., dict(houding=[[a, h] for a, h in kijk], beweging=dict(zaad=57, acties=[[4.8, 'lach', 1.4]])), zoom=1.75, y=.42)
    if os.path.exists(f'{M}/stem/r8.wav'):
        B.reacties(S, 'kijkt naar skivallen')

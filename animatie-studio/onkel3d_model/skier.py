"""De onbekende skier uit de film over een pisteongeval, en (redder.py) de mannen van de bergredding. Zelfde skelet, houdingen en
mondvormen als Onkel in skikleren (figuur4.py), maar slanker, zonder snor, met kort haar onder een helm die af kan ("helm": 0)."""
import math
import bpy
from mathutils import Vector
import figuur as F, figuur2 as G, figuur3 as G3, figuur4 as G4
from onkel3d import hexc
import kind
pi = math.pi
MAAT, HOOFD = .95, 1.0
LAAG = .24                                                                   # hoogte van zijn schoen onder de broek
SCHACHT = ['X ' + n + '.' + s for s in 'LR' for n in ('laars manchet', 'laars band', 'gesp1 dicht', 'gesp2 dicht', 'gesp3 dicht')]
WEG = G.HOED + G.ZAK + ('snor.L', 'snor.R', 'krullen')
KLEUR = dict(skijas='#e2852b', skigeel='#fbf3e0', skibroek='#4b3a5c', helm='#f4efe2', haar='#5a3a22', haar2='#76502f')


def verfnaam(naam, kleur):
    for m in bpy.data.materials:
        if m.name.split('.')[0] == 'OW ' + naam:
            m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = hexc(kleur)


def scene(q, sp, kleur=KLEUR):
    sc, ar, OB = G4.scene(q, sp)
    K = kind.gereedschap(ar, OB)
    for n in ('skijas', 'skigeel', 'skibroek'):
        verfnaam(n, kleur[n])
    HELM = K.mat('helm', kleur['helm'])
    K.verf('X helm', HELM)
    HAAR, LICHT = K.mat('haar', kleur['haar']), K.mat('haar licht', kleur['haar2'])
    # romp en broek smaller: geen schnitzelbuik
    smal = lambda q: Vector((q.x * (.82 + .10 * max(0, min(1, (q.z - 1.0) / .2))), q.y * .84, q.z))
    for n in list(OB):
        if n in ('X j romp', 'X j broek', 'X j streep', 'X j rits'):
            K.schuif(n, smal)
    if kleur is KLEUR:                                                       # broek over de schoen: de schacht eindigt laag, anders steekt hij door een gebogen knie
        for s in 'LR':
            x = sum(w.co.x for w in OB['X laars.' + s].data.vertices) / len(OB['X laars.' + s].data.vertices)
            K.schuif('X laars.' + s, lambda q: q if q.z < LAAG else Vector((x + (q.x - x) * .86, .86 * q.y, LAAG + (q.z - LAAG) * .08)))
    nc = Vector((0, -.235, 1.575))
    K.schuif('neus', lambda q: nc + (q - nc) * .72 + Vector((0, .012, -.008)))
    for s in 'LR':
        K.verf('wenkbrauw.' + s, HAAR)
    K.glimlach()
    K.obj('haar kap', *K.samen(K.bol((0, .040, 1.70), (.224, .203, .186), 32, 18), K.bol((0, .056, 1.62), (.212, .182, .150), 32, 18)), HAAR, 'hoofd')
    n = 0
    for i in range(15):                                                      # kort opzij en achter
        a = math.radians(62 + 236 * i / 14)
        K.lok(n, a, a + .10, 1.590 + .012 * math.sin(i * 2.3), .046, LICHT if i % 3 == 1 else HAAR, .010)
        n += 1
    for i, (a, z) in enumerate(((-58, 1.70), (-40, 1.735), (-22, 1.765), (-4, 1.775), (14, 1.765), (32, 1.745), (50, 1.710))):    # naar opzij gekamd
        K.lok(n, math.radians(46 - i * 3), math.radians(a), z, .042, LICHT if i % 2 else HAAR, .026)
        n += 1
    K.klaar()
    return sc, ar, OB


def zet(p, maat=MAAT, hoofd=HOOFD):
    p = {'pak': 1, 'laars': 1, 'gesp': 4, 'leder': 0, 'zak': 0, 'want': 0, 'helm': 0, 'bril': None, **p, 'ijs': 0, 'dik': 0, 'mist': 0, 'hoedaan': 0}
    P, echt = F.P, F.zet

    def kleiner(q):
        echt(q)
        P['root'].scale = [k * maat for k in P['root'].scale]
        P['hoofd'].scale = (hoofd,) * 3
    F.zet = kleiner
    try:
        G4.zet(p)
    finally:
        F.zet = echt
    for n in WEG + (tuple(SCHACHT) if maat == MAAT else ()):
        F.OB[n].hide_render = True
    for n, o in F.OB.items():                                                # onder de helm past geen haar
        if n.startswith(('Z lok', 'Z haar')):
            o.hide_render = bool(p['helm'])
    F.OB['Z glimlach'].hide_render = max(p.get('mond', (0, 0, 0))) > .12

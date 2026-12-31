"""Uitsmijters: Onkel eindigt met een grapje in plaats van elke keer met dezelfde groet.

    import slotzin
    slotzin.weer(gebieden, '2026-12-29')            # het weerbericht; gebieden zoals bij weerpraat.zinnen
    slotzin.keuze('2026-12-29', nummer=0, over='Sauna oder Pool?', rapport='../extra/rapport')
                                                    # films die eindigen met een vraag "A of B?"; nummer = de hoeveelste film van die dag
    slotzin.pak('regel', '2026-12-29', rapport='../extra/rapport')       # pisteregels en tips
    # {'de': 'Ich? Ich nehm beides ... Pfiat enk, und Tschüss!', 'nl': '... Tschüss!', 'gevoel': ['grap', 'grap', 'afscheid']}  (een naam per stuk zin; voor een keuzevraag ervoor komt er 'vraag' bij)

Bij `keuze` komt dit achter de vraag zelf: "Also, Sauna oder Pool? " + de; "Dus: sauna of buitenbad? " + nl.
De grapjes gaan over Onkel zelf (zijn snor, hoed, buik, schnitzel), nooit over het gebied, het hotel of de zaak. In het weerbericht kiest
het weer van die dag het grapje, dus het klopt altijd. De volgorde ligt vast per dag: hetzelfde grapje komt pas terug als alle andere geweest zijn.
Met `over` (de keuzevraag, Duits of Nederlands) past het grapje bij het onderwerp: zwemmen, eten, vuurwerk ... Met `rapport` (de map met de
bewaarde films) slaat hij grapjes over die de laatste acht dagen al klonken; `al=[...]` doet dat voor films van vandaag die nog niet bewaard zijn.
    python slotzin.py keuze 2026-12-31 --over "Sauna oder Pool?" --rapport ../extra/rapport       # hetzelfde vanaf de opdrachtregel
    python slotzin.py dubbel 2026-12-31 --rapport ../extra/rapport                                # welke grapjes klonken deze week vaker?
Bij gevaar, lawines en ongevallen (`ernst=True`) geen grapje, alleen "Pas goed op jezelf"."""
import datetime
import glob
import json
import os
import re

import stem
import weerpraat

GROET = [('Pfiat enk, und Tschüss!', 'Tot ziens, Tschüss!'), ('Bis morgen, Tschüss!', 'Tot morgen, Tschüss!')]
GROETEN = [GROET[0], ("Macht's gut, und Tschüss!", 'Het ga je goed, Tschüss!'), ('Bis bald, und Tschüss!', 'Tot gauw, Tschüss!'), ('Servus, und Tschüss!', 'Dag hoor, Tschüss!')]
ERNST = ('Passt gut auf euch auf!', 'Pas goed op jezelf!')

GRAP = {      # (Duits, Nederlands); kort, want na ongeveer vijf seconden moet Tschüss vallen
    'keuze': [
        ('Ich? Ich nehm beides, und danach ein Schnitzel!', 'Ik? Ik neem allebei, en daarna een schnitzel!'),
        ('Verratet es mir, ich sag es nur meinem Hut!', 'Vertel het me, ik zeg het alleen tegen mijn hoed!'),
        ('Mein Bauch hat schon entschieden!', 'Mijn buik heeft al gekozen!'),
        ('Wer zuletzt antwortet, zahlt den Kakao!', 'Wie het laatst antwoordt, betaalt de chocolademelk!'),
        ('Ich hab meinen Schnurrbart gefragt, der weiß es auch nicht!', 'Ik heb het mijn snor gevraagd, maar die weet het ook niet!'),
        ('Ich überleg noch, aber zuerst ein Schnitzel!', 'Ik denk nog na, maar eerst een schnitzel!'),
        ('Sagt es laut, ich hör euch bis auf den Berg!', 'Zeg het hardop, ik hoor je tot boven op de berg!'),
    ],
    'regel': [
        ('Merkt euch das, mein Hut merkt sich nämlich gar nix!', 'Onthoud het goed, want mijn hoed onthoudt niks!'),
        ('Wer das kann, kriegt von mir ein Extraschnitzel!', 'Wie dit kan, krijgt van mij een extra schnitzel!'),
        ('Sagt es auch dem Onkel in eurer Familie!', 'Zeg het ook tegen de oom in jouw familie!'),
        ('So einfach ist das, sogar ich hab es verstanden!', 'Zo simpel is het, zelfs ik snap het!'),
        ('Brav sein, dann schmeckt der Kakao doppelt so gut!', 'Doe het netjes, dan smaakt de chocolademelk dubbel zo lekker!'),
        ('Ich hab es mir in den Hut geschrieben, damit ich es nicht vergess!', 'Ik heb het in mijn hoed geschreven, dan vergeet ik het niet!'),
        ('Wenn sogar ich mich dran halte, schafft ihr das auch!', 'Als zelfs ik me eraan houd, dan lukt het jou ook!'),
        ('Mein Schnurrbart hat genickt, also stimmt es!', 'Mijn snor heeft geknikt, dus het klopt!'),
    ],
    'koud': [
        ('Zieht euch warm an, sogar mein Schnurrbart hat Gänsehaut!', 'Kleed je warm aan, zelfs mijn snor heeft kippenvel!'),
        ('Zwei Paar Socken heute, ich trag schon drei!', 'Twee paar sokken vandaag, ik draag er al drie!'),
        ('So kalt, da wärmt nur noch ein Schnitzel!', 'Zo koud, dan helpt alleen nog een schnitzel!'),
    ],
    'sneeuw': [
        ('So, und ich geh jetzt Schnee schaufeln!', 'Zo, en ik ga nu sneeuw scheppen!'),
        ('Wenn ihr einen Schneemann mit Hut seht, das bin ich!', 'Zie je een sneeuwpop met een hoed? Dat ben ik!'),
        ('Mein Hut ist schon ganz weiß, und ich bin noch gar nicht draußen!', 'Mijn hoed is al helemaal wit, en ik ben nog niet eens buiten!'),
    ],
    'zon': [
        ('Und cremt euch ein, sonst schaut ihr aus wie meine Nase!', 'Smeer je goed in, anders zie je eruit als mijn neus!'),
        ('Und ich such jetzt meine Sonnenbrille, die sitzt sicher auf dem Hut!', 'Ik zoek mijn zonnebril, die zit vast op mijn hoed!'),
        ('Und ich leg mich jetzt in den Liegestuhl, natürlich nur zum Messen!', 'Ik ga nu in de ligstoel, alleen om te meten natuurlijk!'),
    ],
    'gewoon': [
        ('Wer mich sucht, ich bin beim Schnitzel!', 'Wie mij zoekt: ik zit bij de schnitzel!'),
        ('Das Wetter hab nicht ich gemacht, ich sag es nur!', 'Ik heb het weer niet gemaakt, ik vertel het alleen!'),
        ('Und jetzt braucht der Wetterfrosch einen Kakao!', 'En nu heeft deze weerman chocolademelk nodig!'),
        ('Und ich häng jetzt meine Socken zum Trocknen auf!', 'En ik ga nu mijn sokken te drogen hangen!'),
        ('Und ich frag jetzt die Kuh, was sie davon hält!', 'En ik ga nu aan de koe vragen wat zij ervan vindt!'),
    ],
}

# grapjes bij het onderwerp van de keuzevraag: (woorden in de vraag, grapjes)
OVER = [
    (r'pool|sauna|spa\b|whirlpool|hallenbad|außenbad|wellness|baden|\w*bad\b|zwem|schwimm|therme', [
        ('Meine Badehose hat auch Hosenträger!', 'Mijn zwembroek heeft ook bretels!'),
        ('Ich geh mit Hut ins Wasser, dann bleibt der Kopf warm!', 'Ik ga met mijn hoed het water in, dan blijft mijn hoofd warm!'),
        ('Ich schwimm wie ein Schnitzel, außen goldbraun und immer obenauf!', 'Ik zwem als een schnitzel: goudbruin, en altijd bovenop!'),
        ('In der Sauna kriegt mein Schnurrbart Locken!', 'In de sauna krijgt mijn snor krullen!')]),
    (r'feuerwerk|vuurwerk|drohne|drone|raketen|fackel|fakkel', [
        ('Mein Schnurrbart zählt schon rückwärts!', 'Mijn snor telt al af!'),
        ('Ich schau zu, und mein Hut schaut mit!', 'Ik kijk, en mijn hoed kijkt mee!'),
        ('Ich nehm den Platz neben dem Kakao!', 'Ik neem de plek naast de chocolademelk!')]),
    (r'pizza|nudel|pasta|burger|schmarrn|suppe|soep|strudel|knödel|käse|fondue|raclette|curry|riebel|steak|menü|menu\b|kuchen|taart|frühstück|ontbijt|dinner|\bessen\b|\beten\b', [
        ('Das Schnitzel in meiner Tasche ist schon eifersüchtig!', 'De schnitzel in mijn borstzak is al jaloers!'),
        ('Ich hab schon bestellt, während ihr noch überlegt!', 'Ik heb al besteld, terwijl jij nog nadenkt!'),
        ('Mein Bauch sagt ja, und zwar zu allem!', 'Mijn buik zegt ja, en wel tegen alles!')]),
    (r'gondel|sessellift|stoeltjeslift|\blift|bergbahn|kabine', [
        ('In der Gondel brauch ich zwei Plätze, einen für den Hut!', 'In de gondel heb ik twee plaatsen nodig, eentje voor mijn hoed!'),
        ('Ich fahr so lang, bis der Kakao alle ist!', 'Ik blijf rondjes rijden tot de chocolademelk op is!')]),
    (r'rodel|schlitten|\bslee|sleeën', [
        ('Beim Rodeln bremst mein Schnurrbart mit!', 'Bij het sleeën remt mijn snor mee!'),
        ('Ich brauch einen Schlitten für mich und einen für mein Schnitzel!', 'Ik heb een slee nodig voor mezelf, en een voor mijn schnitzel!')]),
    (r'musik|muziek|\bdj\b|tanz|dans|walzer|\bwals\b|bühne|konzert|concert|après', [
        ('Wenn ich tanze, wackelt die ganze Hütte!', 'Als ik dans, wiebelt de hele hut!'),
        ('Mein Hut tanzt besser als ich!', 'Mijn hoed danst beter dan ik!')]),
    (r'abfahrt|afdaling|piste|\bski\b|skifahren|skiën|carven|steil', [
        ('Ich bin der Schnellste, aber nur auf dem Weg zur Hütte!', 'Ik ben de snelste, maar alleen op weg naar de hut!'),
        ('Ich fahr hinterher und sammel eure Stöcke ein!', 'Ik rijd erachteraan en raap jullie stokken op!')]),
    (r'zimmer|kamer|suite|chalet|ausschlafen|uitslapen|hotel|\bbett\b', [
        ('Hauptsache, mein Hut kriegt ein eigenes Kissen!', 'Als mijn hoed maar een eigen kussen krijgt!'),
        ('Ich schnarch in beiden, da sind wir ehrlich!', 'Ik snurk overal, laten we eerlijk zijn!')]),
]


def _alles():
    return [g for L in list(GRAP.values()) + [G for _, G in OVER] for g in L]


def geweest(rapport, dag, dagen=8):
    """De Duitse grapjes die in de bewaarde films van de laatste dagen (en van vandaag) klonken, met hoe vaak: {grapje: [film, ...]}."""
    uit, d = {}, datetime.date.fromisoformat(dag)
    for n in range(dagen + 1):
        for f in sorted(glob.glob(os.path.join(rapport or '', (d - datetime.timedelta(n)).isoformat(), '*.json'))) if rapport else ():
            try:
                with open(f, encoding='utf-8') as h:
                    tekst = (_laatste(json.load(h)) or {}).get('tekst') or ''
            except (OSError, ValueError):                  # een kapot bestand mag geen film tegenhouden
                continue
            for de, _ in _alles():
                if de in tekst:
                    uit.setdefault(de, []).append(os.path.basename(f)[:-5])
    return uit


def _slot(lijst, n, groet, al=()):
    """Het n-de grapje uit de lijst, of het eerste daarna dat niet in `al` staat. Zijn ze allemaal al geweest, dan gewoon het n-de."""
    lijst = GRAP[lijst] if isinstance(lijst, str) else lijst
    k = next((i for i in range(len(lijst)) if not any(lijst[(n + i) % len(lijst)][0] in a for a in al)), 0)
    de, nl = lijst[(n + k) % len(lijst)]
    return dict(de=f'{de} {groet[0]}', nl=f'{nl} {groet[1]}', gevoel=['grap'] * len(stem.stukken(de)) + ['afscheid'])


def pak(soort, dag, nummer=0, ernst=False, over='', rapport=None, al=()):
    """Het slot voor deze dag. Geef elke film van dezelfde dag en dezelfde soort een eigen nummer, dan verschillen ze.
    al = eerdere teksten (of grapjes) die niet nog een keer mogen."""
    if ernst:
        return dict(de=f'{ERNST[0]} {GROET[0][0]}', nl=f'{ERNST[1]} {GROET[0][1]}', gevoel=['pasop', 'afscheid'])
    d = datetime.date.fromisoformat(dag).toordinal()
    al = list(al) + list(geweest(rapport, dag))
    groet = GROETEN[(d + nummer) % len(GROETEN)]
    if soort == 'keuze':                       # per dag twee of drie van deze films: elke dag schuift er drie op
        past = [g for w, G in OVER if re.search(w, over, re.I) for g in G]
        vers = [g for g in past if not any(g[0] in a for a in al)]
        if vers:
            return _slot(vers, d + nummer, groet)
        return _slot(soort, d * 3 + nummer, groet, al)
    return _slot(soort, d + nummer, groet, al)


def keuze(dag, nummer=0, over='', rapport=None, al=()):
    return pak('keuze', dag, nummer, over=over, rapport=rapport, al=al)


def weer_van(gebieden, dag):
    """Welke grapjes passen bij het weer van vandaag? Wat vaker past dan andere dingen wisselt per dag af."""
    past = []
    if min(g['berg'] for g in gebieden) <= -8:
        past.append('koud')
    if max(g['sneeuw_cm'] for g in gebieden) >= 5:
        past.append('sneeuw')
    if sum(weerpraat.soort(g) == 'zon' for g in gebieden) * 2 >= len(gebieden):
        past.append('zon')
    return past or ['gewoon']


def weer(gebieden, dag, rapport=None, al=()):
    d = datetime.date.fromisoformat(dag).toordinal()
    past = weer_van(gebieden, dag)
    s = _slot(past[d % len(past)], d // len(past), GROET[1], list(al) + list(geweest(rapport, dag)))       # morgen is er weer een weerbericht
    return dict(de='Viel Spaß auf der Piste! ' + s['de'], nl='Veel plezier op de piste! ' + s['nl'], gevoel=['blij'] + s['gevoel'])


def _laatste(spec):
    o = next((l for l in spec.get('lagen', []) if l['soort'] == 'onkel' and isinstance(l.get('stem'), list) and l['stem']), None)
    return max(o['stem'], key=lambda z: z.get('van', 0)) if o else None


def herken(spec):
    """Staat er een grapje uit deze lijst in de laatste zin, dan hoort daar vanzelf het gevoel "grap" bij (onschuldig kijken, dan een knipoog)."""
    z = _laatste(spec)
    tekst = (z or {}).get('tekst') or ''
    grap = next((de for de, _ in _alles() if de in tekst), None)
    if grap:
        voor = len(stem.stukken(tekst[:tekst.index(grap)])) if tekst.index(grap) else 0
        S, n = stem.stukken(tekst), len(stem.stukken(grap))
        if len(S) > voor + n:
            z['gevoel'] = [stem.raad(s) for s in S[:voor]] + ['grap'] * n + ['afscheid'] * (len(S) - voor - n)
    return spec


def ondertitels(spec, woorden):
    """De ondertitel verklapt het grapje niet: eerst de vraag, dan het grapje als hij het zegt, dan de groet. woorden(zin) geeft de woordtijden."""
    z = _laatste(spec)
    G = (z or {}).get('gevoel')
    if not isinstance(G, list) or 'grap' not in G or not woorden(z):
        return spec
    S, W = stem.stukken(z['tekst']), woorden(z)
    o = next((l for l in spec['lagen'] if l['soort'] == 'ondertitel' and abs(l.get('van', 0) - z['van']) < .2), None)
    N = stem.stukken(o['tekst']) if o else []
    voor, na = G.index('grap'), len(G) - G.index('grap') - G.count('grap')
    if len(S) != len(G) or na < 1 or len(N) < voor + na + 1:
        return spec
    telt = [len(s.split()) for s in S]
    begin = lambda k: z['van'] + W[min(len(W) - 1, round(sum(telt[:k]) * len(W) / sum(telt)))][0] - .08       # vlak voor het eerste woord van stuk k
    t1, t2 = begin(voor) if voor else o['van'], begin(len(S) - na)
    delen = [(' '.join(N[:voor]), o['van'], t1), (' '.join(N[voor:len(N) - na]), t1, t2), (' '.join(N[len(N) - na:]), t2, o.get('tot'))]
    i = spec['lagen'].index(o)
    spec['lagen'][i:i + 1] = [{**o, 'tekst': t, 'van': round(a, 3), **({'tot': round(b, 3)} if b is not None else {})} for t, a, b in delen if t]
    return spec


def _opdrachtregel():
    import argparse
    p = argparse.ArgumentParser(description='Kiest een grapje voor het eind van een film, als json.')
    p.add_argument('soort', choices=('keuze', 'regel', 'dubbel'))
    p.add_argument('dag')
    p.add_argument('--nummer', type=int, default=0)
    p.add_argument('--over', default='')
    p.add_argument('--rapport')
    p.add_argument('--al', action='append', default=[])
    a = p.parse_args()
    if a.soort == 'dubbel':
        for de, F in geweest(a.rapport, a.dag).items():
            if len({re.sub(r'^\d\d\d\d-\d\d-\d\d', '', f) for f in F}) > 1:
                print(f'{len(F)}x {de}  ({", ".join(F)})')
        return
    print(json.dumps(pak(a.soort, a.dag, a.nummer, over=a.over, rapport=a.rapport, al=a.al), ensure_ascii=False))


if __name__ == '__main__' and len(__import__('sys').argv) > 1:
    _opdrachtregel()
elif __name__ == '__main__':
    proef = [dict(naam='Sölden', sneeuw_cm=1, zon_uur=0, berg=-8), dict(naam='Ramsau', sneeuw_cm=7, zon_uur=0, berg=0)]
    zon = [dict(naam='Sölden', sneeuw_cm=0, zon_uur=6, berg=-3), dict(naam='Ramsau', sneeuw_cm=0, zon_uur=5, berg=1)]
    for i in range(6):
        dag = (datetime.date.today() + datetime.timedelta(i)).isoformat()
        print(dag, weer(proef, dag)['nl'], '|', weer(zon, dag)['nl'], '|', keuze(dag)['nl'], '|', keuze(dag, 1)['nl'], '|', pak('regel', dag)['nl'])

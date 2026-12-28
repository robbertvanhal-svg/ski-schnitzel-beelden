"""Uitsmijters: Onkel eindigt met een grapje in plaats van elke keer met dezelfde groet.

    import slotzin
    slotzin.weer(gebieden, '2026-12-29')            # het weerbericht; gebieden zoals bij weerpraat.zinnen
    slotzin.keuze('2026-12-29', nummer=0)           # films die eindigen met een vraag "A of B?"; nummer = de hoeveelste film van die dag
    slotzin.pak('regel', '2026-12-29')              # pisteregels en tips
    # {'de': 'Ich? Ich nehm beides ... Pfiat enk, und Tschüss!', 'nl': '... Tschüss!', 'gevoel': ['grap', 'grap', 'afscheid']}  (een naam per stuk zin; voor een keuzevraag ervoor komt er 'vraag' bij)

Bij `keuze` komt dit achter de vraag zelf: "Also, Sauna oder Pool? " + de; "Dus: sauna of buitenbad? " + nl.
De grapjes gaan over Onkel zelf (zijn snor, hoed, buik, schnitzel), nooit over het gebied, het hotel of de zaak. In het weerbericht kiest
het weer van die dag het grapje, dus het klopt altijd. De volgorde ligt vast per dag: hetzelfde grapje komt pas terug als alle andere geweest zijn.
Bij gevaar, lawines en ongevallen (`ernst=True`) geen grapje, alleen "Pas goed op jezelf"."""
import datetime

import stem
import weerpraat

GROET = [('Pfiat enk, und Tschüss!', 'Tot ziens, Tschüss!'), ('Bis morgen, Tschüss!', 'Tot morgen, Tschüss!')]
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
    ],
}


def _slot(soort, n, groet):
    de, nl = GRAP[soort][n % len(GRAP[soort])]
    return dict(de=f'{de} {groet[0]}', nl=f'{nl} {groet[1]}', gevoel=['grap'] * len(stem.stukken(de)) + ['afscheid'])


def pak(soort, dag, nummer=0, ernst=False):
    """Het slot voor deze dag. Geef elke film van dezelfde dag en dezelfde soort een eigen nummer, dan verschillen ze."""
    if ernst:
        return dict(de=f'{ERNST[0]} {GROET[0][0]}', nl=f'{ERNST[1]} {GROET[0][1]}', gevoel=['pasop', 'afscheid'])
    d = datetime.date.fromisoformat(dag).toordinal()
    if soort == 'keuze':                       # per dag twee of drie van deze films: elke dag schuift er drie op
        return _slot(soort, d * 3 + nummer, GROET[0])
    return _slot(soort, d + nummer, GROET[0])


def keuze(dag, nummer=0):
    return pak('keuze', dag, nummer)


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


def weer(gebieden, dag):
    d = datetime.date.fromisoformat(dag).toordinal()
    past = weer_van(gebieden, dag)
    s = _slot(past[d % len(past)], d // len(past), GROET[1])       # morgen is er weer een weerbericht
    return dict(de='Viel Spaß auf der Piste! ' + s['de'], nl='Veel plezier op de piste! ' + s['nl'], gevoel=['blij'] + s['gevoel'])


def _laatste(spec):
    o = next((l for l in spec.get('lagen', []) if l['soort'] == 'onkel' and isinstance(l.get('stem'), list) and l['stem']), None)
    return max(o['stem'], key=lambda z: z.get('van', 0)) if o else None


def herken(spec):
    """Staat er een grapje uit deze lijst in de laatste zin, dan hoort daar vanzelf het gevoel "grap" bij (onschuldig kijken, dan een knipoog)."""
    z = _laatste(spec)
    tekst = (z or {}).get('tekst') or ''
    grap = next((de for L in GRAP.values() for de, _ in L if de in tekst), None)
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


if __name__ == '__main__':
    proef = [dict(naam='Sölden', sneeuw_cm=1, zon_uur=0, berg=-8), dict(naam='Ramsau', sneeuw_cm=7, zon_uur=0, berg=0)]
    zon = [dict(naam='Sölden', sneeuw_cm=0, zon_uur=6, berg=-3), dict(naam='Ramsau', sneeuw_cm=0, zon_uur=5, berg=1)]
    for i in range(6):
        dag = (datetime.date.today() + datetime.timedelta(i)).isoformat()
        print(dag, weer(proef, dag)['nl'], '|', weer(zon, dag)['nl'], '|', keuze(dag)['nl'], '|', keuze(dag, 1)['nl'], '|', pak('regel', dag)['nl'])

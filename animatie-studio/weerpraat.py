"""Zinnen voor het weerbericht: dezelfde feiten, maar elk gebied anders verteld, zodat het geen rijtje wordt.

    import weerpraat
    zinnen = weerpraat.zinnen(gebieden, '2026-12-24')
    # [{'de': ..., 'nl': ..., 'gevoel': [een naam per stuk zin]}, ...] in de volgorde van gebieden
    v = weerpraat.verhaal(gebieden, '2026-12-24')          # met opbouw: de winnaar van de dag komt als laatste

Een gebied is een dict met naam, sneeuw_cm, zon_uur en berg (graden), en als dat nodig is vol (de volledige naam voor de stem).
Geef ook icoon mee (het icoon van de kaart): staat daar een wolk, dan zegt Onkel "af en toe zon" in plaats van "vaak zon".
Getallen gaan voluit de stem in. De sneeuw is de verwachting voor vandaag, dus nergens staat dat hij al gevallen is. Elke dag begint de afwisseling ergens anders; dezelfde dag geeft altijd dezelfde zinnen."""
import datetime
import re

EEN = ['null', 'eins', 'zwei', 'drei', 'vier', 'fünf', 'sechs', 'sieben', 'acht', 'neun', 'zehn', 'elf', 'zwölf', 'dreizehn', 'vierzehn',
       'fünfzehn', 'sechzehn', 'siebzehn', 'achtzehn', 'neunzehn']
TIEN = {2: 'zwanzig', 3: 'dreißig', 4: 'vierzig', 5: 'fünfzig', 6: 'sechzig', 7: 'siebzig', 8: 'achtzig', 9: 'neunzig'}


def zahl(n):
    n = int(round(n))
    if n < 0:
        return 'minus ' + zahl(-n)
    if n < 20:
        return EEN[n]
    if n > 99:
        return str(n)
    t, e = divmod(n, 10)
    return ('' if not e else ('ein' if e == 1 else EEN[e]) + 'und') + TIEN[t]


def grad(n):
    return 'ein Grad' if round(n) == 1 else 'minus ein Grad' if round(n) == -1 else zahl(n) + ' Grad'


def cm(n):
    return 'ein Zentimeter' if round(n) == 1 else zahl(n) + ' Zentimeter'


# Zes gebieden per film: houd daarom minstens zes vormen per soort (veel mag vijf), dan komt geen zin twee keer.
# per soort weer: (Duits, Nederlands, gevoel per stuk). {n} naam, {s} sneeuw, {g} graden.
# Hooguit twee stukken per gebied en niet elke keer de graden: die staan altijd op het bord. Zo blijft het filmpje kort.
VORM = {
    'veel': [                                                                                    # 10 cm of meer
        ('{n}: {s} Neuschnee! Do lacht das Herz.', '{n}: {s} verse sneeuw! Daar word je blij van.', ('blij', 'gezellig')),
        ('Wer braucht eine Schaufel? {n}, mit {s}!', 'Wie heeft er een schop nodig? {n}, met {s} sneeuw!', ('vraag', 'blij')),
        ('{n}: {s} Neuschnee bei {g} am Berg.', '{n}: {s} verse sneeuw, {g} op de berg.', ('trots',)),
        ('Und {n} … {s} Neuschnee!', 'En {n}... {s} verse sneeuw!', ('spanning', 'blij')),
        ('In {n} hat Frau Holle fleißig geschüttelt: {s} Neuschnee!', 'In {n} heeft Vrouw Holle flink geschud: {s} verse sneeuw!', ('blij',)),
        ('{s} Neuschnee in {n} (da stapft man ordentlich).', '{n}: {s} verse sneeuw (dat wordt stevig stappen).', ('trots', 'terzijde')),
    ],
    'wat': [                                                                                     # 1 tot 9 cm
        ('{n}: rund {s} Neuschnee bei {g}.', '{n}: {s} verse sneeuw, {g} op de berg.', ('feit',)),
        ('Neuschnee in {n}? Ja, rund {s}!', 'Verse sneeuw in {n}? Ja, {s}!', ('vraag', 'blij')),
        ('In {n} rund {s} Neuschnee (besser als nix).', '{n}: {s} verse sneeuw (beter dan niks).', ('feit', 'terzijde')),
        ('Und {n}? Da gibt es rund {s} Neuschnee!', 'En {n}? Daar valt {s} verse sneeuw!', ('vraag', 'blij')),
        ('{n} bekommt rund {s} Neuschnee dazu.', '{n} krijgt er {s} verse sneeuw bij.', ('gezellig',)),
        ('Frisch angezuckert: {n}, mit rund {s} Neuschnee!', 'Met een laagje poedersuiker: {n}, {s} verse sneeuw!', ('blij',)),
    ],
    'zon': [                                                                                     # 3 uur zon of meer
        ('{n}: die Sonne schaut oft vorbei!', '{n}: geregeld zon!', ('blij',)),
        ('Wo ist die Sonne? Oft in {n}!', 'Waar is de zon? Vaak in {n}!', ('vraag', 'blij')),
        ('{n}: oft Sonne bei {g} am Berg.', '{n}: geregeld zon, {g} op de berg.', ('feit',)),
        ('Sonnenbrille einpacken! In {n} scheint oft die Sonne.', 'Zonnebril mee! In {n} schijnt geregeld de zon.', ('blij', 'gezellig')),
        ('Und {n}? Sonne, und zwar oft!', 'En {n}? Zon, en geregeld ook!', ('vraag', 'blij')),
        ('In {n} oft Sonne (Nase eincremen).', '{n}: geregeld zon (smeer je neus in).', ('gezellig', 'terzijde')),
    ],
    'beetje': [                                                                                  # 1 tot 3 uur zon
        ('{n}: ab und zu Sonne bei {g} am Berg.', '{n}: af en toe zon, {g} op de berg.', ('gezellig',)),
        ('In {n} spielt die Sonne Verstecken …', '{n}: de zon speelt verstoppertje.', ('spanning',)),
        ('Und {n}? Ab und zu Sonne.', 'En {n}? Af en toe zon.', ('vraag', 'gezellig')),
        ('In {n} kommt die Sonne ab und zu auf Besuch!', 'In {n} komt de zon af en toe op bezoek!', ('blij',)),
        ('{n}: einmal Wolken, einmal Sonne.', '{n}: dan weer wolken, dan weer zon.', ('gezellig',)),
        ('Ab und zu Sonne in {n} (ein bisserl was geht immer).', '{n}: af en toe zon (een beetje is ook goed).', ('feit', 'terzijde')),
    ],
    'grijs': [
        ('{n}: grau und wechselhaft bei {g} am Berg.', '{n}: grijs en wisselvallig, {g} op de berg.', ('feit',)),
        ('In {n} grau und wechselhaft (Hüttenwetter).', '{n}: grijs en wisselvallig (weer voor de hut).', ('feit', 'terzijde')),
        ('Und {n}? Grau und wechselhaft.', 'En {n}? Grijs en wisselvallig.', ('vraag', 'feit')),
        ('{n} hat heute die graue Haube auf.', '{n} heeft vandaag een grijze muts op.', ('gezellig',)),
        ('In {n} versteckt sich die Sonne meistens.', 'In {n} verstopt de zon zich meestal.', ('spanning',)),
        ('{n}: viel Grau, wenig Sonne (Zeit für einen Kakao).', '{n}: veel grijs, weinig zon (tijd voor warme chocolademelk).', ('feit', 'terzijde')),
    ],
}
KOUDST = (' Und {g}, am kältesten!', ' En {g}, het koudst van allemaal!', 'trots')


def soort(g):
    s = g['sneeuw_cm']
    if s < 1 and g['zon_uur'] >= 3 and g.get('icoon') in ('wolk', 'zonwolk'):      # het bord toont wolken: dan niet "vaak zon" zeggen
        return 'beetje'
    return 'veel' if s >= 10 else 'wat' if s >= 1 else 'zon' if g['zon_uur'] >= 3 else 'beetje' if g['zon_uur'] >= 1 else 'grijs'


def zinnen(gebieden, dag):
    teller = {}
    start = datetime.date.fromisoformat(dag).toordinal()
    kou = sorted(round(g['berg']) for g in gebieden)
    uit = []
    for g in gebieden:
        k = soort(g)
        i = teller[k] = teller.get(k, start) + 1
        de, nl, gevoel = VORM[k][i % len(VORM[k])]
        graden, sneeuw = grad(g['berg']), cm(g['sneeuw_cm'])
        z = dict(de=de.format(n=g.get('vol', g['naam']), s=sneeuw, g=graden, G=graden[0].upper() + graden[1:]),
                 nl=nl.format(n=g['naam'], s=f"{round(g['sneeuw_cm'])} cm", g=f"{round(g['berg'])}°"), gevoel=list(gevoel))
        if len(kou) > 2 and round(g['berg']) == kou[0] < min(kou[1], -7):          # alleen als er echt één het koudst is
            if graden in z['de']:                                                # de graden zijn al genoemd
                z = dict(de=z['de'] + ' Am kältesten von allen!', nl=z['nl'] + ' Het koudst van allemaal!', gevoel=z['gevoel'] + [KOUDST[2]])
            else:
                z = dict(de=z['de'] + KOUDST[0].format(g=graden), nl=z['nl'] + KOUDST[1].format(g=f"{round(g['berg'])}°"), gevoel=z['gevoel'] + [KOUDST[2]])
        uit.append(z)
    return uit


# De winnaar van de dag komt als laatste. Alleen feiten: hij heeft echt het meeste van de gebieden in dit filmpje.
WINNAAR = {
    'sneeuw': [
        ('Und am meisten Schnee kriegt heute … {n}! {S}!', 'En de meeste sneeuw krijgt vandaag... {n}! {s}!', ('spanning', 'blij', 'trots')),
        ('Und der Gewinner ist … {n}! {S} Neuschnee!', 'En de winnaar is... {n}! {s} verse sneeuw!', ('spanning', 'blij', 'trots')),
        ('Das Beste kommt zum Schluss: {n}, mit {s} Neuschnee!', 'Het beste komt als laatste: {n}, met {s} verse sneeuw!', ('spanning', 'blij')),
        ('Und Platz eins beim Neuschnee? {n}, mit {s}!', 'En op nummer één met verse sneeuw? {n}, met {s}!', ('vraag', 'blij')),
    ],
    'enige': [                                                                                   # nergens anders valt iets
        ('Von den {N} kriegt heute nur eines Neuschnee … {n}! {S}!', 'Maar één van de {M} krijgt vandaag verse sneeuw... {n}! {s}!', ('spanning', 'blij', 'trots')),
        ('Und der Gewinner ist … {n}! {S} Neuschnee, sonst hat keiner was.', 'En de winnaar is... {n}! {s} verse sneeuw, de rest krijgt niks.', ('spanning', 'blij', 'feit')),
    ],
    'zon': [
        ('Und am meisten Sonne hat heute … {n}!', 'En de meeste zon heeft vandaag... {n}!', ('spanning', 'blij')),
        ('Und der Gewinner ist … {n}, mit der meisten Sonne!', 'En de winnaar is... {n}, met de meeste zon!', ('spanning', 'blij')),
        ('Das Beste kommt zum Schluss: {n}, mit der meisten Sonne!', 'Het beste komt als laatste: {n}, met de meeste zon!', ('spanning', 'blij')),
        ('Und Platz eins bei der Sonne? {n}!', 'En op nummer één met zon? {n}!', ('vraag', 'blij')),
    ],
}
AANLOOP = [('{N} Skigebiete, ein Gewinner. Ratet mit!', '{N} skigebieden, één winnaar. Raad je mee?', ('spanning', 'blij')),
           ('Und wer gewinnt heute? Ratet mit!', 'En wie wint er vandaag? Raad je mee?', ('vraag', 'blij'))]
TITEL = dict(sneeuw='Wie krijgt de meeste sneeuw?', enige='Wie krijgt er sneeuw?', zon='Wie krijgt de meeste zon?')
TELWOORD = {3: 'Drie', 4: 'Vier', 5: 'Vijf', 6: 'Zes', 7: 'Zeven', 8: 'Acht'}


def winnaar(gebieden):
    """(soort, gebied) van de winnaar van de dag, of None als er geen duidelijke is. Gelijke stand telt niet, ook niet na afronden op hele centimeters."""
    if len(gebieden) < 3:
        return None
    S = sorted(gebieden, key=lambda g: -g['sneeuw_cm'])
    if round(S[0]['sneeuw_cm']) >= 1:
        if round(S[0]['sneeuw_cm']) == round(S[1]['sneeuw_cm']):
            return None
        return ('enige' if S[1]['sneeuw_cm'] < .1 else 'sneeuw'), S[0]
    Z = sorted(gebieden, key=lambda g: -g['zon_uur'])
    return ('zon', Z[0]) if soort(Z[0]) == 'zon' and Z[0]['zon_uur'] >= Z[1]['zon_uur'] + 1 else None


def verhaal(gebieden, dag, ernst=False):
    """Het weerbericht met een opbouw: de winnaar van de dag (de meeste sneeuw, of zonder sneeuw de meeste zon) komt als laatste.
    Geeft dict(gebieden = de nieuwe volgorde, zinnen = zoals zinnen(), aanloop = zin bij de kaart van heel Oostenrijk, titel = de vraag op het bord).
    aanloop en titel zijn None als er geen duidelijke winnaar is of bij gevaarlijk weer (ernst=True); dan blijft alles zoals het was."""
    w = None if ernst else winnaar(gebieden)
    if not w:
        return dict(gebieden=list(gebieden), zinnen=zinnen(gebieden, dag), aanloop=None, titel=None)
    k, g = w
    rij, n = [q for q in gebieden if q is not g] + [g], datetime.date.fromisoformat(dag).toordinal()
    Z = zinnen(rij, dag)
    de, nl, gevoel = WINNAAR[k][n % len(WINNAAR[k])]
    s = cm(g['sneeuw_cm'])
    Z[-1] = dict(de=de.format(n=g.get('vol', g['naam']), s=s, S=s[0].upper() + s[1:], N=zahl(len(rij))), nl=nl.format(n=g['naam'], s=f"{round(g['sneeuw_cm'])} cm", M=TELWOORD.get(len(rij), str(len(rij))).lower()), gevoel=list(gevoel))
    de, nl, gevoel = AANLOOP[n % 2 if len(rij) in TELWOORD else 1]
    return dict(gebieden=rij, zinnen=Z, titel=TITEL[k],
                aanloop=dict(de=de.format(N=zahl(len(rij)).capitalize()), nl=nl.format(N=TELWOORD.get(len(rij))), gevoel=list(gevoel)))


INLEIDING = re.compile(r'(?:Und am meisten (?:Schnee kriegt|Sonne hat) heute|Und der Gewinner ist|Das Beste kommt zum Schluss|Und Platz eins bei[^?]*|Von den \w+ kriegt heute nur eines Neuschnee)\s*[…:?]')


def onthul(spec, woordtijden):
    """Bij de winnaar verklappen bord, kaart en ondertitel de naam pas als Onkel hem zegt; tot dan staat de kaart van heel Oostenrijk er weer."""
    if not spec.get('weerbeeld'):
        return spec
    L = spec.get('lagen', [])
    for z in [z for l in L if l['soort'] == 'onkel' and isinstance(l.get('stem'), list) for z in l['stem']]:
        m, W = INLEIDING.match(z.get('tekst') or ''), woordtijden(z)
        if not m or not W:
            continue
        n, van = len(re.findall(r'\w+', m.group(0))), z.get('van', 0)
        bij = lambda soort: next((l for l in L if l['soort'] == soort and abs(l.get('van', -9) - van) < .05), None)
        b, o, k = bij('bord'), bij('ondertitel'), next((l for l in L if l['soort'] == 'kaart' and isinstance(l.get('licht'), list)), None)
        d = re.match(r'(.+?(?:\.\.\.|:|\?|laatste)),?\s+(.+)', o['tekst']) if o else None
        if not (b and k and d) or n >= len(W):
            continue
        t = round(van + W[n][0] - .08, 3)
        if t - van < .5:
            continue
        zon = 'Sonne' in z['tekst']
        L.insert(L.index(b), {**b, 'kop': 'De winnaar', 'tekst': TITEL['zon' if zon else 'enige' if 'nur eines' in z['tekst'] or 'sonst hat keiner' in z['tekst'] else 'sneeuw'], 'tot': t})
        L.insert(L.index(o), {**o, 'tekst': d.group(1), 'tot': t})
        b['van'], o['van'], o['tekst'] = t, t, d.group(2)[0].upper() + d.group(2)[1:]
        k['licht'] = [q for a, i in k['licht'] for q in ([[a, -1], [t, i]] if abs(a - van) < .05 else [[a, i]])]
        if spec.get('slotbord', True):                     # op het laatste bord staat de winnaar nog eens, met de bron klein eronder
            cm_ = re.search(r'\d+ cm', b['tekst'])
            s = max((l for l in L if l['soort'] == 'bord'), key=lambda l: l.get('van', 0))
            if s.get('kop') == 'Bron' and s.get('van', 0) > t and (zon or cm_):
                s.update(kop='Winnaar: ' + b['kop'].split(' · ')[0], tekst='de meeste zon van vandaag' if zon else cm_[0] + ' verse sneeuw', klein='Bron: ' + s['tekst'])
    return spec


if __name__ == '__main__':
    proef = [dict(naam='St. Anton', vol='St. Anton am Arlberg', sneeuw_cm=1, zon_uur=0, berg=-8), dict(naam='Sölden', sneeuw_cm=0, zon_uur=2, berg=-11),
             dict(naam='Kitzbühel', sneeuw_cm=0, zon_uur=0, berg=-4), dict(naam='Nassfeld', sneeuw_cm=0, zon_uur=5, berg=-2),
             dict(naam='Obertauern', sneeuw_cm=14, zon_uur=0, berg=-7), dict(naam='Ramsau', vol='Ramsau am Dachstein', sneeuw_cm=1, zon_uur=0, berg=1)]
    for z in zinnen(proef, datetime.date.today().isoformat()):
        print(z['de'], '\n   ', z['nl'], '\n   ', z['gevoel'])

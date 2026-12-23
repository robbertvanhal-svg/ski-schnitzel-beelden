"""Zinnen voor het weerbericht: dezelfde feiten, maar elk gebied anders verteld, zodat het geen rijtje wordt.

    import weerpraat
    zinnen = weerpraat.zinnen(gebieden, '2026-12-24')
    # [{'de': ..., 'nl': ..., 'gevoel': [een naam per stuk zin]}, ...] in de volgorde van gebieden

Een gebied is een dict met naam, sneeuw_cm, zon_uur en berg (graden), en als dat nodig is vol (de volledige naam voor de stem).
Getallen gaan voluit de stem in. De sneeuw is de verwachting voor vandaag, dus nergens staat dat hij al gevallen is. Elke dag begint de afwisseling ergens anders; dezelfde dag geeft altijd dezelfde zinnen."""
import datetime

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


# per soort weer: (Duits, Nederlands, gevoel per stuk). {n} naam, {s} sneeuw, {g} graden
VORM = {
    'veel': [                                                                                    # 10 cm of meer
        ('{n}: {s} Neuschnee! Do lacht das Herz. Und {g} am Berg.', '{n}: {s} verse sneeuw! Daar word je blij van. {g} op de berg.', ('blij', 'gezellig', 'feit')),
        ('Und jetzt haltet euch fest … {s} Neuschnee in {n}! Bei {g} am Berg.', 'Hou je vast... {s} verse sneeuw in {n}! {g} op de berg.', ('spanning', 'blij', 'feit')),
        ('Wer braucht eine Schaufel? In {n} gibt es {s} Neuschnee! Am Berg {g}.', 'Wie heeft er een schop nodig? {n}: {s} verse sneeuw! {g} op de berg.', ('vraag', 'blij', 'feit')),
    ],
    'wat': [                                                                                     # 1 tot 9 cm
        ('{n}: rund {s} Neuschnee! Am Berg {g}.', '{n}: {s} verse sneeuw! {g} op de berg.', ('blij', 'feit')),
        ('Neuschnee in {n}? Ja, rund {s}! Und {g} am Berg.', 'Verse sneeuw in {n}? Ja, {s}! {g} op de berg.', ('vraag', 'blij', 'feit')),
        ('In {n} rund {s} Neuschnee (besser als nix). Am Berg {g}.', '{n}: {s} verse sneeuw (beter dan niks). {g} op de berg.', ('feit', 'terzijde', 'feit')),
        ('In {n} kommt frischer Schnee dazu! Rund {s}. {G} am Berg.', '{n} krijgt er sneeuw bij! {s}. {g} op de berg.', ('blij', 'gezellig', 'feit')),
    ],
    'zon': [                                                                                     # 3 uur zon of meer
        ('{n}: die Sonne schaut oft vorbei! Am Berg {g}.', '{n}: geregeld zon! {g} op de berg.', ('blij', 'feit')),
        ('Wo ist die Sonne? In {n} schaut sie oft vorbei! {G} am Berg.', 'Waar is de zon? In {n}, geregeld! {g} op de berg.', ('vraag', 'blij', 'feit')),
        ('Sonnenbrille nicht vergessen! In {n} schaut oft die Sonne vorbei. Am Berg {g}.', 'Zonnebril mee! In {n} geregeld zon. {g} op de berg.', ('blij', 'gezellig', 'feit')),
    ],
    'beetje': [                                                                                  # 1 tot 3 uur zon
        ('{n}: ab und zu Sonne. Am Berg {g}.', '{n}: af en toe zon. {g} op de berg.', ('gezellig', 'feit')),
        ('In {n} spielt die Sonne Verstecken … ab und zu schaut sie vorbei. {G} am Berg.', '{n}: de zon speelt verstoppertje. {g} op de berg.', ('spanning', 'gezellig', 'feit')),
        ('Und {n}? Ab und zu Sonne. Am Berg {g}.', 'En {n}? Af en toe zon. {g} op de berg.', ('vraag', 'gezellig', 'feit')),
    ],
    'grijs': [
        ('{n}: grau und wechselhaft. Am Berg {g}.', '{n}: grijs en wisselvallig. {g} op de berg.', ('feit', 'feit')),
        ('In {n} grau und wechselhaft (Hüttenwetter). {G} am Berg.', '{n}: grijs en wisselvallig (weer voor de hut). {g} op de berg.', ('feit', 'terzijde', 'feit')),
        ('Und {n}? Grau und wechselhaft. {G} am Berg.', 'En {n}? Grijs en wisselvallig. {g} op de berg.', ('vraag', 'feit', 'feit')),
    ],
}
KOUDST = (' Am kältesten auf unserer Karte!', ' op de berg, het koudst van allemaal!', 'trots')


def soort(g):
    s = g['sneeuw_cm']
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
            z = dict(de=z['de'] + KOUDST[0], nl=z['nl'].replace(' op de berg.', KOUDST[1]), gevoel=z['gevoel'] + [KOUDST[2]])
        uit.append(z)
    return uit


if __name__ == '__main__':
    proef = [dict(naam='St. Anton', vol='St. Anton am Arlberg', sneeuw_cm=1, zon_uur=0, berg=-8), dict(naam='Sölden', sneeuw_cm=0, zon_uur=2, berg=-11),
             dict(naam='Kitzbühel', sneeuw_cm=0, zon_uur=0, berg=-4), dict(naam='Nassfeld', sneeuw_cm=0, zon_uur=5, berg=-2),
             dict(naam='Obertauern', sneeuw_cm=14, zon_uur=0, berg=-7), dict(naam='Ramsau', vol='Ramsau am Dachstein', sneeuw_cm=1, zon_uur=0, berg=1)]
    for z in zinnen(proef, datetime.date.today().isoformat()):
        print(z['de'], '\n   ', z['nl'], '\n   ', z['gevoel'])

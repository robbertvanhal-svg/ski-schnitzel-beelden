"""Dagelijks weerbericht-filmpje met Onkel Wiener (story 1080x1920), voor vandaag of morgen.

Haalt het bergweer op bij drie onafhankelijke bronnen (Open-Meteo met vier weermodellen, MET Norway en GeoSphere
Austria, zie weerbronnen.py), neemt de mediaan en formuleert voorzichtig waar de bronnen het oneens zijn.
Onkel Wiener spreekt Oostenrijks Duits (edge-tts, Jonas) met Nederlandse ondertiteling; weerbericht.py rendert.

Gebruik (op de pc):
  python onkel_wiener_weer.py --dag morgen --uit C:\\pad\\story-onkel-wiener.mp4 ^
      --tts-python C:\\Users\\Robbert\\Tools\\edge-tts-venv\\Scripts\\python.exe ^
      --muziek C:\\Users\\Robbert\\Documents\\De-Ski-Schnitzel\\kit\\muziek
Opties: --dag vandaag|morgen|JJJJ-MM-DD, --data weer.json (eigen weerdata), --geen-stem (test zonder stem).
Naast het filmpje komt een .json met alle losse bronwaarden, om de verwachting na te kijken.
Elk filmpje eindigt op "Tschüss!" (vaste regel van Robbert).
"""
import datetime, json, os, random, subprocess, sys, tempfile
import ow_film, weerbronnen

HERE = os.path.dirname(os.path.abspath(__file__))

GEBIEDEN = [  # naam, lat, lon, hoogte berg, hoogte dal, uitspraak
    ('St. Anton', 47.13, 10.27, 2650, 1304, 'Sankt Anton'),
    ('Ischgl', 47.01, 10.29, 2800, 1377, 'Ischgl'),
    ('Sölden', 46.97, 11.01, 3250, 1368, 'Sölden'),
    ('Kitzbühel', 47.45, 12.39, 2000, 762, 'Kitzbühel'),
    ('Obertauern', 47.25, 13.56, 2313, 1740, 'Obertauern'),
    ('Nassfeld', 46.56, 13.28, 2020, 610, 'Nassfeld'),
]
DAGEN = ['MAANDAG', 'DINSDAG', 'WOENSDAG', 'DONDERDAG', 'VRIJDAG', 'ZATERDAG', 'ZONDAG']
MAANDEN = ['JANUARI', 'FEBRUARI', 'MAART', 'APRIL', 'MEI', 'JUNI', 'JULI', 'AUGUSTUS',
           'SEPTEMBER', 'OKTOBER', 'NOVEMBER', 'DECEMBER']
EENHEDEN = ['nul', 'een', 'twee', 'drie', 'vier', 'vijf', 'zes', 'zeven', 'acht', 'negen', 'tien',
            'elf', 'twaalf', 'dertien', 'veertien', 'vijftien', 'zestien', 'zeventien', 'achttien', 'negentien']
TIENTALLEN = {20: 'twintig', 30: 'dertig', 40: 'veertig', 50: 'vijftig', 60: 'zestig', 70: 'zeventig', 80: 'tachtig', 90: 'negentig'}

def getal(n):
    n = int(round(n))
    if n < 0: return 'min ' + getal(-n)
    if n < 20: return EENHEDEN[n]
    if n < 100:
        t, e = divmod(n, 10)
        if e == 0: return TIENTALLEN[t * 10]
        return EENHEDEN[e] + ('ën' if e in (2, 3) else 'en') + TIENTALLEN[t * 10]
    return str(n)

# Elke zin = een feit + een afsluiter. Feiten en afsluiters worden per filmpje geschud en niet herhaald;
# ongeveer de helft van de gebieden krijgt een echte Oostenrijkse slagzin (SLAG), de rest een gewone afsluiter (SLOT).
FEIT = {
    'zon': [("strahlender Sonnenschein, {B} am Berg.", "stralende zon, {B} op de berg."),
            ("Sonne pur, {B} am Berg.", "volop zon, {B} op de berg."),
            ("blauer Himmel und {B} am Berg.", "blauwe lucht en {B} op de berg."),
            ("die Sonne lacht, {B} am Berg.", "de zon lacht, {B} op de berg.")],
    'zonwolk': [("Sonne und ein paar Wolken, {B} am Berg.", "zon en een paar wolken, {B} op de berg."),
                ("ab und zu Sonne, {B} am Berg.", "af en toe zon, {B} op de berg."),
                ("mal Sonne, mal Wolken, {B} am Berg.", "soms zon, soms wolken, {B} op de berg."),
                ("die Sonne schaut immer wieder vorbei, {B} am Berg.", "de zon komt steeds even kijken, {B} op de berg.")],
    'wolk': [("ein bisserl grau, aber trocken. {B} am Berg.", "wat grijs, maar droog. {B} op de berg."),
             ("bewölkt, {B} am Berg.", "bewolkt, {B} op de berg."),
             ("die Sonne macht heute Pause, {B} am Berg.", "de zon neemt even pauze, {B} op de berg."),
             ("Wolken am Himmel, {B} am Berg.", "wolken aan de hemel, {B} op de berg.")],
    'regen': [("etwas Niederschlag, {B} am Berg.", "wat neerslag, {B} op de berg."),
              ("es wird nass, {B} am Berg.", "het wordt nat, {B} op de berg.")],
    'sneeuw': [("rund {cm} cm Neuschnee, {B} am Berg.", "rond de {cm} cm verse sneeuw, {B} op de berg."),
               ("es schneit! Etwa {cm} cm, {B} am Berg.", "het sneeuwt! Ongeveer {cm} cm, {B} op de berg."),
               ("Frau Holle schickt rund {cm} cm, {B} am Berg.", "Vrouw Holle stuurt rond de {cm} cm, {B} op de berg."),
               ("etwa {cm} cm frischer Schnee, {B} am Berg.", "ongeveer {cm} cm verse sneeuw, {B} op de berg."),
               ("es kommen rund {cm} cm dazu, {B} am Berg.", "er komt rond de {cm} cm bij, {B} op de berg.")],
    'onzeker': [("wechselhaft, um die {B} am Berg.", "wisselvallig, rond de {B} op de berg."),
                ("das Wetter ist sich nicht einig, um die {B} am Berg.", "het weer is het niet eens met zichzelf, rond de {B} op de berg.")],
}
SLAG = {   # Oostenrijkse slagzinnen (Duits/dialect, Nederlandse ondertitel)
    'zon': [("Kaiserwetter, wie's im Büchl steht!", "Keizerweer, zoals het in het boekje staat!"), ("Leiwand!", "Geweldig!"),
            ("A Traum!", "Een droom!"), ("Bärig!", "Machtig mooi!"), ("Da geht einem das Herz auf!", "Daar gaat je hart van open!")],
    'zonwolk': [("Passt scho!", "Komt goed!"), ("Des geht si aus!", "Dat gaat helemaal lukken!"),
                ("Gemma, gemma!", "Kom op, gaan we!"), ("Besser als im Büro!", "Beter dan op kantoor!")],
    'wolk': [("Wurscht, gemma Ski fahren!", "Maakt niet uit, we gaan skiën!"), ("Passt scho!", "Komt goed!"),
             ("Nur ned hudeln!", "Rustig aan, geen haast!"), ("Dann halt früher auf die Hütte!", "Dan maar eerder de hut in!")],
    'regen': [("Zach, aber wurscht!", "Vervelend, maar het zij zo!"), ("Dann halt früher auf die Hütte!", "Dan maar eerder de hut in!")],
    'sneeuw': [("Des is a Wahnsinn!", "Dat is waanzin!"), ("Ur leiwand!", "Echt geweldig!"), ("Pack ma's!", "Kom, we gaan ervoor!"),
               ("Do legst di nieder!", "Daar val je van achterover!"), ("Juchhe, es schneit!", "Joechei, het sneeuwt!")],
    'onzeker': [("Schau ma mal, dann seh ma scho!", "Eerst kijken, dan zien we wel!"), ("Nix is fix!", "Niets staat vast!")],
}
SLOT = {   # gewone afsluiters
    'zon': [("Herrlich!", "Heerlijk!"), ("Wunderbar!", "Prachtig!"), ("Sonnencreme nicht vergessen!", "Zonnebrand niet vergeten!")],
    'zonwolk': [("Auch super!", "Ook top!"), ("Sehr fein!", "Heel fijn!"), ("Da kann man nicht klagen!", "Daar valt niet over te klagen!")],
    'wolk': [("Einfach Ski fahren!", "Gewoon skiën!"), ("Die Pisten sind trotzdem da!", "De pistes liggen er toch!"), ("Haube auf!", "Muts op!")],
    'regen': [("Kapuze auf!", "Capuchon op!")],
    'sneeuw': [("Pulver, jawohl!", "Poeder, jawohl!"), ("Herrlich!", "Heerlijk!"), ("Ski Heil!", "Ski Heil!"), ("So soll es sein!", "Zo hoort het!")],
    'onzeker': [("Schauen wir mal!", "Even afwachten!")],
}
_stapel = {}
def _pak(naam, lijst):
    """Trekt een regel uit een geschudde stapel; pas als alles op is komt er iets terug."""
    if not _stapel.get(naam): _stapel[naam] = random.sample(lijst, len(lijst))
    return _stapel[naam].pop()

def zinnen(a, slagzin=False):
    """Geeft (Duits voor de ballon, Duits voor de stem, Nederlandse ondertitel)."""
    ic = a['icoon']; n, u = a['naam'], a.get('uitspraak', a['naam'])
    B = f"{a['berg']}°"; cm = a.get('sneeuw_cm', 0)
    if a.get('kans_neerslag') and not a.get('onzeker'):     # minderheid van de bronnen verwacht neerslag: dat is de afsluiter
        fd, fn = _pak('feit-' + ic, FEIT[ic])
        sd, sn = ("Ein paar Flocken sind möglich!", "Een paar vlokjes zijn mogelijk!") if a['berg'] <= 1 else ("Ein paar Tropfen sind möglich!", "Een paar druppels zijn mogelijk!")
    else:
        soort = 'onzeker' if a.get('onzeker') else ic
        fd, fn = _pak('feit-' + soort, FEIT[soort])
        sd, sn = _pak(('slag-' if slagzin else 'slot-') + soort, (SLAG if slagzin else SLOT)[soort])
    d = f"{{n}}: {fd} {sd}"; nl = f"{{n}}: {fn} {sn}"
    stem = d.format(n=u, B=f"{a['berg']} Grad".replace('-', 'minus '), cm=cm).replace(' cm', ' Zentimeter')
    return d.format(n=n, B=B, cm=cm), stem, nl.format(n=n, B=B, cm=cm)

def main():
    ap = ow_film.argumenten(__doc__)
    ap.add_argument('--dag', default='vandaag', help='vandaag, morgen of JJJJ-MM-DD')
    ap.add_argument('--data', help='eigen weerdata: [{naam, lat, lon, berg, dal, icoon, sneeuw_cm, zon_uur}]')
    a = ap.parse_args()
    if a.seed is not None: random.seed(a.seed)
    if a.fonts: os.environ['SKI_FONTS'] = a.fonts.rstrip('\\/') + os.sep
    nu = datetime.date.today()
    dag = {'vandaag': nu, 'morgen': nu + datetime.timedelta(days=1)}.get(a.dag) or datetime.date.fromisoformat(a.dag)
    morgen = dag > nu
    if a.data:
        gebieden = json.load(open(a.data, encoding='utf-8')); bronnen = ['eigen data']
    else:
        basis = [dict(naam=g[0], lat=g[1], lon=g[2], berg_m=g[3], dal_m=g[4], uitspraak=g[5]) for g in GEBIEDEN]
        gebieden, bronnen = weerbronnen.haal(basis, dag)
    for g in gebieden:
        if g['icoon'] == 'regen': g['icoon_kaart'] = 'wolk'
        if g.get('sneeuw_cm', 0) >= 1: g['extra'] = f"ca. {g['sneeuw_cm']} cm"
        elif g['icoon'] in ('zon', 'zonwolk') and g.get('zon_uur', 0) >= 1: g['extra'] = f"{g['zon_uur']} u zon"
    datum = f"{DAGEN[dag.weekday()]} {dag.day} {MAANDEN[dag.month - 1]}"
    muziek = a.muziek
    if os.path.isdir(muziek):
        muziek = os.path.join(muziek, random.choice(sorted(f for f in os.listdir(muziek) if f.lower().endswith('.mp3'))))
    wat = 'für morgen' if morgen else 'von heute'; wat_nl = 'voor morgen' if morgen else 'van vandaag'
    intro = random.choice([
        (f"Grüß Gott, liebe Skifreunde! Hier ist der Onkel Wiener mit dem Bergwetter {wat}!", f"Dag, beste skivrienden! Hier is Onkel Wiener met het bergweer {wat_nl}!"),
        (f"Servus, Skifreunde! Der Onkel Wiener mit dem Bergwetter {wat}!", f"Servus, skivrienden! Onkel Wiener met het bergweer {wat_nl}!"),
        (f"Griaß euch, Skifreunde! Zeit für das Bergwetter {wat}!", f"Gegroet, skivrienden! Tijd voor het bergweer {wat_nl}!"),
        (f"Habe die Ehre! Der Onkel Wiener hat das Bergwetter {wat} für euch!", f"Aangenaam! Onkel Wiener heeft het bergweer {wat_nl} voor jullie!"),
        (f"Servus beinand! Schauen wir aufs Bergwetter {wat}!", f"Servus allemaal! We kijken naar het bergweer {wat_nl}!")])
    outro = random.choice(([
        ("Viel Spaß morgen auf der Piste! Tschüss!", "Veel plezier morgen op de piste! Tschüss!"),
        ("Ski wachseln nicht vergessen! Pfiat euch und Tschüss!", "Vergeet je ski's niet te waxen! Het ga jullie goed en Tschüss!"),
        ("Früh aufstehen zahlt sich aus! Baba und Tschüss!", "Vroeg opstaan loont! Dag dag en Tschüss!")] if morgen else [
        ("Bis morgen auf der Piste! Tschüss!", "Tot morgen op de piste! Tschüss!"),
        ("Und danach: Einkehrschwung! Pfiat euch und Tschüss!", "En daarna: de hut in! Het ga jullie goed en Tschüss!"),
        ("Ski Heil, meine Lieben! Baba und Tschüss!", "Ski Heil, lieve mensen! Dag dag en Tschüss!")]))
    aantal = max(2, round(len(gebieden) * 0.5))             # ongeveer de helft krijgt een Oostenrijkse slagzin
    met_slag = set(random.sample(range(len(gebieden)), min(aantal, len(gebieden))))
    regels = [(intro[0], intro[0], intro[1])] + [zinnen(g, i in met_slag) for i, g in enumerate(gebieden)] + [(outro[0], outro[0], outro[1])]
    cfg = dict(kop='BERGWEER MORGEN' if morgen else 'BERGWEER', datum=datum, dag=dag.isoformat(), muziek=muziek,
               bron=' · '.join(bronnen), intro=regels[0][0], outro=regels[-1][0],
               ondertitels=[r[2] for r in regels],
               gebieden=[dict(naam=g['naam'], lat=g['lat'], lon=g['lon'], berg=g['berg'], dal=g['dal'],
                              icoon=g.get('icoon_kaart', g['icoon']), extra=g.get('extra', ''), tekst=r[0])
                         for g, r in zip(gebieden, regels[1:-1])])
    tmp = tempfile.mkdtemp(prefix='onkelwiener_')
    if not a.geen_stem:
        stem = []; woorden = []
        for i, (_, spraak, _nl) in enumerate(regels):
            wav = os.path.join(tmp, f'{i:02d}.wav')
            woorden.append(ow_film.spreek(a.tts_python, spraak, wav)); stem.append(wav)
        cfg['stem'] = stem; cfg['woorden'] = woorden
    cj = os.path.join(tmp, 'config.json')
    json.dump(cfg, open(cj, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    ruw = os.path.join(tmp, 'ruw.mp4')
    subprocess.run([sys.executable, os.path.join(HERE, 'weerbericht.py'), cj, ruw], check=True)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', ruw, '-c:v', 'copy', '-af', 'loudnorm=I=-15:TP=-1.5',
                    '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-movflags', '+faststart', a.uit], check=True)
    cfg.pop('stem', None); cfg.pop('woorden', None)
    cfg['controle'] = [dict(naam=g['naam'], onzeker=g.get('onzeker', []), kans_neerslag=g.get('kans_neerslag', False),
                            bronnen=g.get('bronnen', {})) for g in gebieden]
    json.dump(cfg, open(os.path.splitext(a.uit)[0] + '.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('klaar:', a.uit)

if __name__ == '__main__':
    main()

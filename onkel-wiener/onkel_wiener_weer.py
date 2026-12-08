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

_beurt = {}
def zinnen(a):
    """Geeft (Duits voor de ballon, Duits voor de stem, Nederlandse ondertitel)."""
    ic = a['icoon']; n, u = a['naam'], a.get('uitspraak', a['naam'])
    B = f"{a['berg']}°"; cm = a.get('sneeuw_cm', 0)
    keuzes = {
        'zon': [("{n}: strahlender Sonnenschein! {B} am Berg. Herrlich!", "{n}: stralende zon! {B} op de berg. Heerlijk!"),
                ("{n}: Sonne pur, {B} am Berg. Wunderbar!", "{n}: volop zon, {B} op de berg. Prachtig!")],
        'zonwolk': [("{n}: Sonne und ein paar Wolken, {B} am Berg. Passt!", "{n}: zon en een paar wolken, {B} op de berg. Prima!"),
                    ("{n}: ab und zu Sonne, {B} am Berg. Auch super!", "{n}: af en toe zon, {B} op de berg. Ook top!")],
        'wolk': [("{n}: ein bisserl grau, aber trocken! {B} am Berg.", "{n}: wat grijs, maar droog! {B} op de berg."),
                 ("{n}: bewölkt, {B} am Berg. Einfach Ski fahren!", "{n}: bewolkt, {B} op de berg. Gewoon skiën!")],
        'regen': [("{n}: etwas Niederschlag, {B} am Berg. Kapuze auf!", "{n}: wat neerslag, {B} op de berg. Capuchon op!")],
        'sneeuw': [("{n}: rund {cm} cm Neuschnee, {B} am Berg. Pulver, jawohl!", "{n}: rond de {cm} cm verse sneeuw, {B} op de berg. Poeder, jawohl!"),
                   ("{n}: es schneit! Etwa {cm} cm, {B} am Berg. Herrlich!", "{n}: het sneeuwt! Ongeveer {cm} cm, {B} op de berg. Heerlijk!"),
                   ("{n}: auch hier Neuschnee, rund {cm} cm. {B} am Berg.", "{n}: ook hier verse sneeuw, rond de {cm} cm. {B} op de berg."),
                   ("{n}: etwa {cm} cm frischer Schnee, {B} am Berg. Ski Heil!", "{n}: ongeveer {cm} cm verse sneeuw, {B} op de berg. Ski Heil!")],
    }
    if a.get('onzeker'):                                # bronnen oneens: voorzichtig formuleren
        d, nl = ("{n}: wechselhaft, um die {B} am Berg. Schauen wir mal!", "{n}: wisselvallig, rond de {B} op de berg. Even afwachten!")
    elif a.get('kans_neerslag'):
        wat = ('Flocken', 'vlokjes') if a['berg'] <= 1 else ('Tropfen', 'druppels')
        basis = {'zon': ('viel Sonne', 'veel zon'), 'zonwolk': ('Sonne und Wolken', 'zon en wolken'), 'wolk': ('bewölkt', 'bewolkt')}[ic]
        d = "{n}: %s, {B} am Berg. Ein paar %s sind möglich!" % (basis[0], wat[0])
        nl = "{n}: %s, {B} op de berg. Een paar %s zijn mogelijk!" % (basis[1], wat[1])
    else:
        k = _beurt.get(ic, random.randrange(len(keuzes[ic]))); _beurt[ic] = k + 1      # afwisselen, niet steeds dezelfde zin
        d, nl = keuzes[ic][k % len(keuzes[ic])]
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
    if morgen:
        intro = random.choice([
            ("Grüß Gott, liebe Skifreunde! Hier ist der Onkel Wiener mit dem Bergwetter für morgen!", "Dag, beste skivrienden! Hier is Onkel Wiener met het bergweer voor morgen!"),
            ("Servus, Skifreunde! Der Onkel Wiener mit dem Bergwetter für morgen!", "Servus, skivrienden! Onkel Wiener met het bergweer voor morgen!")])
        outro = ("Viel Spaß morgen auf der Piste! Tschüss!", "Veel plezier morgen op de piste! Tschüss!")
    else:
        intro = random.choice([
            ("Grüß Gott, liebe Skifreunde! Hier ist der Onkel Wiener mit dem Bergwetter!", "Dag, beste skivrienden! Hier is Onkel Wiener met het bergweer!"),
            ("Servus, Skifreunde! Der Onkel Wiener mit dem Bergwetter von heute!", "Servus, skivrienden! Onkel Wiener met het bergweer van vandaag!"),
            ("Guten Morgen! Zeit für das Bergwetter mit dem Onkel Wiener!", "Goedemorgen! Tijd voor het bergweer met Onkel Wiener!")])
        outro = ("Bis morgen auf der Piste! Tschüss!", "Tot morgen op de piste! Tschüss!")
    regels = [(intro[0], intro[0], intro[1])] + [zinnen(g) for g in gebieden] + [(outro[0], outro[0], outro[1])]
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

"""Dagelijks weerbericht-filmpje met Onkel Wiener (story 1080x1920).

Haalt het bergweer op bij Open-Meteo, schrijft enthousiaste zinnen, laat de gratis
Microsoft-stem (edge-tts, Florian) ze inspreken en rendert het filmpje met weerbericht.py.

Gebruik (op de pc):
  python onkel_wiener_weer.py --uit C:\\pad\\story-onkel-wiener.mp4 ^
      --tts-python C:\\Users\\Robbert\\Tools\\edge-tts-venv\\Scripts\\python.exe ^
      --muziek C:\\Users\\Robbert\\Documents\\De-Ski-Schnitzel\\kit\\muziek ^
      --fonts C:\\Users\\Robbert\\Documents\\De-Ski-Schnitzel\\kit\\fonts
Opties: --data weer.json (eigen weerdata i.p.v. Open-Meteo), --geen-stem (test zonder stem).
Elk filmpje eindigt op "Tschüss!" (vaste regel van Robbert).
"""
import argparse, datetime, json, os, random, subprocess, sys, tempfile, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
STEM = 'de-DE-FlorianMultilingualNeural'
STEM_OPTS = ['--rate=+6%', '--pitch=+8Hz', '--volume=+10%']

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

def icoon(code, sneeuw_cm):
    if sneeuw_cm >= 1 or code in (71, 73, 75, 77, 85, 86): return 'sneeuw'
    if code in (0, 1): return 'zon'
    if code == 2: return 'zonwolk'
    if code in (51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82): return 'regen'
    return 'wolk'

def haal_weer():
    lats, lons, elev = [], [], []
    for g in GEBIEDEN:
        lats += [g[1], g[1]]; lons += [g[2], g[2]]; elev += [g[3], g[4]]
    url = ('https://api.open-meteo.com/v1/forecast?latitude=' + ','.join(map(str, lats)) +
           '&longitude=' + ','.join(map(str, lons)) + '&elevation=' + ','.join(map(str, elev)) +
           '&daily=temperature_2m_max,weather_code,snowfall_sum,sunshine_duration'
           '&timezone=Europe%2FVienna&forecast_days=1')
    data = json.load(urllib.request.urlopen(url, timeout=30))
    uit = []
    for i, g in enumerate(GEBIEDEN):
        b, d = data[2 * i]['daily'], data[2 * i + 1]['daily']
        cm = round((b['snowfall_sum'][0] or 0))
        zon_u = round((b['sunshine_duration'][0] or 0) / 3600)
        uit.append(dict(naam=g[0], uitspraak=g[5], lat=g[1], lon=g[2],
                        berg=round(b['temperature_2m_max'][0]), dal=round(d['temperature_2m_max'][0]),
                        code=b['weather_code'][0], sneeuw_cm=cm, zon_uur=zon_u))
    return uit

def zinnen(a):
    """Geeft (tekst voor de ballon, tekst voor de stem)."""
    ic = a['icoon']; n, u = a['naam'], a.get('uitspraak', a['naam'])
    B, Bw = f"{a['berg']}°", getal(a['berg'])
    cm = a.get('sneeuw_cm', 0)
    keuzes = {
        'zon': [(f"{n}: stralende zon! {B} boven. Herrlich!", f"{u}: stralende zon! {Bw} graden boven. Herrlich!"),
                (f"{n}: volop zon, {B} op de berg. Wunderbar!", f"{u}: volop zon, {Bw} graden op de berg. Wunderbar!")],
        'zonwolk': [(f"{n}: zon en een paar wolkjes, {B} op de berg. Prima!", f"{u}: zon en een paar wolkjes, {Bw} op de berg. Prima!"),
                    (f"{n}: af en toe zon, {B} boven. Ook top!", f"{u}: af en toe zon, {Bw} graden boven. Ook top!")],
        'wolk': [(f"{n}: wat grijs, maar droog! {B}.", f"{u}: wat grijs, maar droog! {Bw} graden."),
                 (f"{n}: bewolkt, {B} op de berg. Gewoon skiën!", f"{u}: bewolkt, {Bw} graden op de berg. Gewoon skiën!")],
        'regen': [(f"{n}: wat neerslag, {B} boven. Kap op!", f"{u}: wat neerslag, {Bw} graden boven. Kap op, hè!")],
        'sneeuw': [(f"{n}: {cm} cm verse sneeuw! Poedertijd, jawohl!", f"{u}: {getal(cm)} centimeter verse sneeuw! Poedertijd, jawohl!")
                   if cm >= 1 else (f"{n}: het sneeuwt! {B} boven. Jawohl!", f"{u}: het sneeuwt! {Bw} graden boven. Jawohl!")],
    }
    return random.choice(keuzes[ic])

def spreek(tts_python, tekst, uit_mp3):
    subprocess.run([tts_python, '-m', 'edge_tts', '--voice', STEM, *STEM_OPTS, '--text', tekst,
                    '--write-media', uit_mp3], check=True)

def trim(mp3, wav):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', mp3, '-af',
                    'silenceremove=start_periods=1:start_threshold=-45dB,areverse,'
                    'silenceremove=start_periods=1:start_threshold=-45dB,areverse,apad=pad_dur=0.05',
                    '-ar', '44100', wav], check=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--uit', required=True)
    ap.add_argument('--data')
    ap.add_argument('--muziek', required=True, help='mp3-bestand of map met mp3s (willekeurige keuze)')
    ap.add_argument('--fonts')
    ap.add_argument('--tts-python', default=sys.executable)
    ap.add_argument('--geen-stem', action='store_true')
    ap.add_argument('--seed', type=int)
    a = ap.parse_args()
    if a.seed is not None: random.seed(a.seed)
    if a.fonts: os.environ['SKI_FONTS'] = a.fonts.rstrip('\\/') + os.sep
    gebieden = json.load(open(a.data, encoding='utf-8')) if a.data else haal_weer()
    for g in gebieden:
        g.setdefault('icoon', icoon(g.get('code', 3), g.get('sneeuw_cm', 0)))
        if g['icoon'] == 'regen': g['icoon_kaart'] = 'wolk'
        extra = []
        if g.get('sneeuw_cm', 0) >= 1: extra.append(f"{g['sneeuw_cm']} cm")
        elif g['icoon'] in ('zon', 'zonwolk') and g.get('zon_uur', 0) >= 1: extra.append(f"{g['zon_uur']} u zon")
        if extra: g['extra'] = extra[0]
    nu = datetime.date.today()
    datum = f"{DAGEN[nu.weekday()]} {nu.day} {MAANDEN[nu.month - 1]}"
    muziek = a.muziek
    if os.path.isdir(muziek):
        muziek = os.path.join(muziek, random.choice([f for f in os.listdir(muziek) if f.lower().endswith('.mp3')]))
    intro = random.choice([
        ("Grüß Gott, liebe Skifreunde! Hier is Onkel Wiener met het bergweer!",) * 2,
        ("Servus, Skifreunde! Onkel Wiener hier, met het bergweer van vandaag!",) * 2,
        ("Guten Morgen! Tijd voor het bergweer met Onkel Wiener!",) * 2])
    outro = ("Tot morgen op de piste! Tschüss!", "Servus, en tot morgen op de piste! Tschüss!")
    regels = [intro] + [zinnen(g) for g in gebieden] + [outro]
    cfg = dict(datum=datum, muziek=muziek, bron='Open-Meteo', intro=regels[0][0], outro=regels[-1][0],
               gebieden=[dict(naam=g['naam'], lat=g['lat'], lon=g['lon'], berg=g['berg'], dal=g['dal'],
                              icoon=g.get('icoon_kaart', g['icoon']), extra=g.get('extra', ''), tekst=r[0])
                         for g, r in zip(gebieden, regels[1:-1])])
    tmp = tempfile.mkdtemp(prefix='onkelwiener_')
    if not a.geen_stem:
        stem = []
        for i, (_, spraak) in enumerate(regels):
            mp3 = os.path.join(tmp, f'{i:02d}.mp3'); wav = os.path.join(tmp, f'{i:02d}.wav')
            spreek(a.tts_python, spraak, mp3); trim(mp3, wav); stem.append(wav)
        cfg['stem'] = stem
    cj = os.path.join(tmp, 'config.json')
    json.dump(cfg, open(cj, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    ruw = os.path.join(tmp, 'ruw.mp4')
    subprocess.run([sys.executable, os.path.join(HERE, 'weerbericht.py'), cj, ruw], check=True)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', ruw, '-c:v', 'copy', '-af', 'loudnorm=I=-15:TP=-1.5',
                    '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-movflags', '+faststart', a.uit], check=True)
    json.dump(cfg, open(os.path.splitext(a.uit)[0] + '.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('klaar:', a.uit)

if __name__ == '__main__':
    main()

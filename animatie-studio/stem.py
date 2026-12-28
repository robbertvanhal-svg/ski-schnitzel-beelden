"""De stem van Onkel Wiener: Steirisch gekleurd en met gevoel per zinsdeel.

  from stem import spreek
  woorden = spreek(tts_python, 'Servus! Heute gibt es viel Neuschnee.', 'zin01.wav')

De zin wordt in stukken geknipt (na . ! ? en :). Elk stuk krijgt een eigen gevoel, dus een eigen tempo, toonhoogte en
sterkte, en een eigen rust erna. Terug komen de woordtijden [[begin, duur, "woord"], ...] van de hele zin.
Alleen de gesproken tekst verandert; de Nederlandse ondertitel blijft zoals hij is.
Proef zonder geluid:  python stem.py "Heute ist das Wetter gut!"
"""
import array
import json
import math
import os
import re
import subprocess
import sys
import wave

try:
    import voordracht                          # laat de zinnen doorlopen en legt nadruk; heeft numpy nodig
except ImportError:
    voordracht = None
try:
    import klank                               # haalt de digitale klank eruit: kamer, adem en warmte; heeft numpy nodig
except ImportError:
    klank = None

HIER = os.path.dirname(os.path.abspath(__file__))
STEM = 'de-AT-JonasNeural'
HZ = 44100

# ---------- Steirisch. Bron: teksten in dialect uit het Ennstal en beschrijvingen van de steirische klanken (zie STEM.md).
ZINSDEEL = [                                   # eerst hele uitdrukkingen; een hoofdletter aan het begin blijft
    (r'(?:hawidere|habidere|habedere|hawedere|habediehre)', 'habe die Ehre'),
    (r'baba und tschüss', 'pfiat enk und Tschüss'), (r'grüß euch', 'griaß enk'), (r'grüß gott', 'griaß Gott'),
    (r'schauen wir uns', 'schau ma uns'), (r'schauen wir', 'schau ma'), (r'gehen wir', 'gemma'), (r'haben wir', 'hamma'),
    (r'sind wir', 'samma'), (r'habt ihr', 'habts'), (r'seid ihr', 'seids'), (r'ihr schreibt', 'es schreibts'), (r'ein bisschen', 'a bissl'),
    (r'ein wenig', 'a weng'), (r'zu Hause', 'dahoam'), (r'nach Hause', 'hoam'), (r'(ist|wird) (?:es )?(?:sehr |eis|spiegel)?glatt', lambda m: ('is' if m.group(1).lower() == 'ist' else 'wird') + (' es' if ' es ' in m.group(0) else '') + ' hal'), (r'schreibt es', 'schreibts es'), (r'kommt gut', 'kemmts guat'), (r'gibt es', "gibt's"), (r'mit dem', 'mitm'), (r'ich weiß', 'i woaß'),
    (r'nicht mehr(?! als\b)(?=\W)', 'neama'), (r'reg dich nicht(?: so)? auf', 'budel di net so auf'),
    (r'eine der (?=\w+(st|sch)en\b)', 'oane von de '), (r'(zwei|drei|vier|fünf) der (?=[A-ZÄÖÜ])', r'\1 von de '),
]
VAST = r'\{[^}]*\}|Tag der offenen Tür|(?:Hotel|Gasthof|Gasthaus|Pension|Familie|Restaurant|Haus|[Zz]ur|[Zz]um)(?: (?:zur|zum|am|der|[A-ZÄÖÜ][\w-]+))+'
LICHT = dict(ich='i', nicht='net', nichts='nix', ist='is', sind='san', wir='mir', euch='enk', dich='di', mich='mi', ein='a', eine='a', einen='an',
             einem='an', das='des', schon='scho', noch='no', heute='heit', gut='guat', gute='guate', guten='guatn', guter='guata', gutes='guats',
             daheim='dahoam', hinauf='aufi', hinüber='umi', hinunter='owi', herunter='owa', hinein='eini', hinaus='aussi', liebe='liabe',
             lieber='liaba', lieben='liabn', schauen='schaun', zusammen='zamm', freunde='freind', skifreunde='skifreind')
STEVIG = dict(der='da', was='wos', etwas='wos', jetzt='hiatz', kein='koa', keine='koa', keinen='koan', klein='kloan', kleine='kloane', kleiner='kloana',
              kleines='kloans', zwei='zwoa', eins='oans', heiß='hoaß', aber='oba', oder='oda', immer='imma', wieder='wieda', über='üba',
              kalt='kolt', kalte='kolte', alt='olt', alte='olte', alles='olles', macht='mocht', machen='mochn', sonne='sunn', neuschnee='neischnee',
              neu='nei', neue='neiche', wetter='wetta', bergwetter='bergwetta', winter='winta', wasser='wossa', tag='tog', nacht='nocht', abend='obnd',
              hütte='hüttn', piste='pistn', jause='jausn', kinder='kinda', mein='mei', dein='dei', genug='gnua', ruhe='ruah', gemütlich='gmiatlich',
              sagen='sogn', sagt='sogt', haben='hobn', hat='hot', leute='leit', freude='freid', euer='enka', plötzlich='gach', waschen='woschn', könntest='kannast',
              geworden='wordn', gefallen='gfolln', gesehen='gsehn', zentimeter='zentimeta')
NAAMWOORD = {'leute', 'freude', 'freunde', 'skifreunde', 'lieben', 'sonne', 'neuschnee', 'wetter', 'bergwetter', 'winter', 'wasser', 'tag', 'nacht', 'abend', 'hütte',
             'piste', 'jause', 'kinder', 'ruhe', 'zentimeter'}


def steirisch(tekst, sterkte=1, vast=()):
    """0 = zoals geschreven, 1 = lichte kleur, 2 = stevig. Namen blijven staan: geef ze mee in vast of schrijf {Alte Post}."""
    if sterkte <= 0:
        return re.sub(r'[{}]', '', tekst)
    namen = []

    def bewaar(m):                                 # namen en vaste uitdrukkingen blijven letterlijk staan
        namen.append(m.group(0).strip('{}'))
        return f'\x01{len(namen) - 1}\x02'
    for n in sorted(vast, key=len, reverse=True):
        tekst = re.sub(re.escape(n), bewaar, tekst)
    tekst = re.sub(VAST, bewaar, tekst)
    for a, b in ZINSDEEL:
        def vervang(m, b=b):
            n = b(m) if callable(b) else m.expand(b)
            return n[0].upper() + n[1:] if m.group(0)[0].isupper() else n
        tekst = re.sub(r'(?i:\b' + a.replace('[A-ZÄÖÜ]', '\\w') + (r'\b)' if not a.endswith(')') else ')'), vervang, tekst)
    kaart = {**LICHT, **(STEVIG if sterkte > 1 else {})}

    def woord(m):
        w, k = m.group(0), m.group(0).lower()
        if k not in kaart:
            return w
        hoofd = w[0].isupper()
        begin = not re.search(r'[^\s"„“(]', re.split(r'[.!?:]', tekst[:m.start()])[-1])
        if hoofd and k not in NAAMWOORD and (not begin or k in ('alt', 'alte', 'neu', 'neue')):
            return w                               # deel van een naam, zoals Alte Post
        if k == 'ein' and re.match(r'\s*([.,!?;:…]|$|und\b|oder\b)', tekst[m.end():]):
            return w                               # kehrt bei uns ein!
        n = kaart[k]
        return n[0].upper() + n[1:] if hoofd else n
    tekst = re.sub(r"(?<![\w\x01])[A-Za-zÄÖÜäöüß]+(?![A-Za-zÄÖÜäöüß'’-])", woord, tekst)
    return re.sub('\x01(\\d+)\x02', lambda m: namen[int(m.group(1))], tekst)


# ---------- gevoel: (tempo %, toonhoogte Hz, sterkte %, rust erna in s)
GEVOEL = {
    'groet': (6, 14, 14, .28), 'blij': (8, 11, 14, .28), 'trots': (-1, 5, 12, .34), 'feit': (3, 1, 10, .28), 'vraag': (1, 9, 10, .46),
    'gezellig': (-5, -4, 8, .34), 'spanning': (-9, -8, 8, .55), 'pasop': (-6, -3, 16, .42), 'terzijde': (-2, -11, 4, .24), 'citaat': (6, 17, 13, .28), 'afscheid': (-2, 10, 14, .28),
    'grap': (4, 9, 14, .40),                         # de uitsmijter vlak voor de groet, zie slotzin.py
}
# de bergstem: Hz lager laten inspreken, hoe groot zijn borst en keel klinken (1 = zoals de computerstem) en hoeveel % rustiger
# en zijn vaste middentoon in Hz: daar komt elk stukje bij terug, zodat hij de hele film dezelfde man blijft
BERGSTEM = {'gewoon': (0, 1., 0, 160), 'midden': (-10, .98, -6, 144), 'warm': (-13, .955, 2, 145), 'laag': (-20, .93, 3, 134), 'extra': (-32, .88, 5, 117)}
# halve tonen die een heel stuk hoger of lager ligt dan zijn vaste middentoon: een enthousiaste verteller tilt hele zinnen op en laat een geheimpje zakken
GOLF = float(os.environ.get('ONKEL_GOLF', '0'))         # 1 = hele zinnen optillen en laten zakken (opname 17), 0 = zoals de gekozen stem (opname 15)
HOOGTE = {'blij': 1.8, 'trots': 1.6, 'citaat': 1.4, 'groet': .8, 'vraag': .9, 'afscheid': .7, 'grap': .9, 'feit': 0., 'pasop': -.4, 'gezellig': -1.2, 'spanning': -1.3, 'terzijde': -1.9}
VUUR = float(os.environ.get('ONKEL_VUUR', '1'))         # 0 = rustige verteller, 1 = enthousiast
HARDER = {'groet': 1.5, 'blij': 2., 'trots': 1.2, 'citaat': 1.5, 'afscheid': 1.5, 'vraag': .5}      # dB harder als hij enthousiast is
LUID = -20.                                            # dB: zo luid spreekt hij elk stukje in
DIEP, GROOT, RUSTIG, ANKER = BERGSTEM.get(os.environ.get('ONKEL_BERGSTEM', ''), BERGSTEM['midden'])
ZACHTER = {'terzijde': 3., 'spanning': 2., 'gezellig': 1.5, 'feit': 1.}      # dB zachter na het inspreken: het volume van edge-tts maakt bijna geen verschil, en de eindmix van maak.py haalt er nog ongeveer een kwart af
TEMPO = {'groet': 5.0, 'blij': 5.2, 'trots': 4.6, 'feit': 4.9, 'vraag': 4.7, 'gezellig': 4.2, 'spanning': 3.9, 'pasop': 4.2, 'afscheid': 4.4,
         'terzijde': 4.6, 'citaat': 5.1, 'grap': 5.0}                      # lettergrepen per seconde
WOORDEN = [
    ('afscheid', r'\b(tschüss|pfiat|baba|auf wiedersehen)\b'), ('groet', r'^\W*(servus|hawidere|habedere|habe die ehre|hallo|griaß|grüß|guten morgen)\b'),
    ('blij', r'\b(endlich|vorbei|aufgehört)\b.*!'),
    ('pasop', r'\b(vorsicht|achtung|\w*glatt|hal|aufpassen|pass(t)? auf|lawinen\w*|gefahr|gefährlich\w*|nie allein|niemals|gesperrt|sturmwarnung)\b'),
    ('gezellig', r'\b(gemütlich\w*|stube|kachelofen|\w*schnaps|jause|kaiserschmarrn|saunas?|ruhe|kerzen|daheim|friedenslicht|heiligabend)\b'),
    ('blij', r'\b(herrlich\w*|neuschnee|juhu|jawohl|super|endlich|sonne|weihnachten|spaß|powder|pulverschnee)\b'),
    ('trots', r'\b(größte\w*|höchste\w*|längste\w*|älteste\w*|weltcup)\b'),
]


def raad(stuk):
    """Kiest het gevoel van een stuk zin uit de woorden en het leesteken."""
    if re.match(r'\s*\(', stuk):
        return 'terzijde'                              # (iets wat hij er zachtjes achteraan zegt)
    if re.match(r'\s*[„"“]', stuk):
        return 'citaat'                                # hij speelt even iemand anders na
    for naam, zoek in WOORDEN:
        if re.search(zoek, stuk, re.I):
            return naam
    return 'vraag' if stuk.rstrip().endswith('?') else 'blij' if stuk.rstrip().endswith('!') else 'spanning' if stuk.rstrip().endswith(('…', '...')) and len(stuk.split()) <= 8 else 'feit'      # een lange zin met … vertelt hij gewoon, alleen het eind blijft hangen


def stukken(tekst):
    """Knipt na . ! ? … en :, maar niet na een korte aanloop (Sölden:), in afkortingen (St. Anton), getallen, heel korte stukken of midden in een „citaat“."""
    uit = []
    for s in re.split(r'(?<=[.!?…:)“])\s+|\s+(?=\()', tekst.strip()):
        if uit and (uit[-1].count('„') > uit[-1].count('“') or uit[-1].count('(') > uit[-1].count(')') or uit[-1].endswith(':') and len(uit[-1].split()) < 5 and not s.startswith(('„', '"', '“')) or re.search(r'\b(St|Dr|ca|bzw|z\.B|\d+)\.$', uit[-1]) or not re.search(r'\w', s)):
            uit[-1] += ' ' + s
        else:
            uit.append(s)
    return uit


def lettergrepen(woorden):
    klinker = 'aeiouyäöü'
    return sum(max(1, sum(1 for i, c in enumerate(w) if c in klinker and (i == 0 or w[i - 1] not in klinker))) for w in map(str.lower, woorden))


def rustiger(W, g):
    """Hoeveel procent langzamer een stuk moet als hij het afraffelt (0 = goed zo). Een getal in cijfers telt als weinig lettergrepen,
    dus vergissen kan alleen naar de veilige kant: dan blijft het tempo zoals het was."""
    duur = sum(d for _, d, _ in W)
    if len(W) < 3 or duur <= 0:
        return 0
    tempo = lettergrepen([w for *_, w in W]) / duur
    return min(18, round(100 * (1 - (TEMPO[g] + .3) / tempo))) if tempo > TEMPO[g] + .8 else 0


def _inspreken(tts_python, tekst, basis, g, trager=0, kort=True):
    r, p, v, _ = GEVOEL[g]
    r -= trager + RUSTIG
    p += DIEP
    tts = os.path.join(HIER, '..', 'onkel-wiener', 'tts.py')
    subprocess.run([tts_python, tts, '--voice', STEM, '--text', tekst, '--mp3', basis + '.mp3', '--json', basis + '.json',
                    f'--rate={r:+d}%', f'--volume={v:+d}%', f'--pitch={p:+d}Hz'], check=True, timeout=90, env={'ONKEL_TTS_FORMAAT': 'audio-24khz-96kbitrate-mono-mp3', **os.environ})
    ruw = subprocess.run(['ffmpeg', '-v', 'error', '-i', basis + '.mp3', '-ac', '1', '-ar', str(HZ), '-f', 's16le', '-'],
                         capture_output=True, check=True).stdout
    a = array.array('h', ruw)
    luid = [i for i in range(0, len(a), 32) if abs(a[i]) > 184]        # -45 dB
    if not luid:
        raise RuntimeError('geen geluid bij: ' + tekst)
    i0, i1 = max(0, luid[0] - 220), min(len(a), luid[-1] + 900)
    with open(basis + '.json', encoding='utf-8') as f:
        W = [[max(0., t - i0 / HZ), d, w] for t, d, w in json.load(f)]
    for eind in ('.mp3', '.json'):
        os.remove(basis + eind)
    return kortere_rust(a[i0:i1], W) if kort else (a[i0:i1], W)


def nadrukwoorden(stuk, W):
    """Nummers in W van de woorden die in de tekst tussen *sterretjes* staan."""
    plat = lambda w: re.sub(r'\W', '', w).lower()
    uit, i = [], 0
    for t in stuk.split():
        if not plat(t):
            continue
        j = next((k for k in range(i, min(len(W), i + 4)) if plat(W[k][2]) == plat(t)), None)
        if j is not None:
            i = j + 1
            if '*' in t:
                uit.append(j)
    if not uit and VUUR and len(W) >= 4:                                 # geen sterretje: dan krijgt het laatste zelfstandig naamwoord de nadruk
        kan = [k for k in range(1, len(W)) if re.match(r'[A-ZÄÖÜ][a-zäöüß]{3,}', W[k][2])]
        uit = kan[-1:]
    return uit


def rust_na(s, g, volgend):
    """Seconden stilte na een stukje. Voor de verrassing langer, tussen „hij zegt:“ en het citaat juist kort."""
    if s.rstrip().endswith(('…', '...')):
        return .8 - .2 * VUUR
    if s.rstrip().endswith(':'):
        return .16
    return .22 if volgend == 'terzijde' else GEVOEL[g][3] * (1 - (.28 if not GOLF else .2 if g in ('spanning', 'pasop') else .45) * VUUR)


def voeg_samen(S, G):
    """Buurzinnen met hetzelfde gevoel gaan in één keer door de computerstem: dan praat hij door in plaats van steeds opnieuw te beginnen."""
    T, H = [], []
    for s, g in zip(S, G):
        if T and g == H[-1] and g not in ('citaat', 'terzijde', 'groet') and not T[-1].rstrip().endswith(('…', '...', ':')) and len((T[-1] + ' ' + s).split()) <= 28:
            T[-1] += ' ' + s
        else:
            T.append(s)
            H.append(g)
    return T, H


def kortere_rust(a, W, meer_dan=.38, wordt=.30, komma=(.12, .26, .10)):
    """Een te lange stilte binnen een stukje wordt korter, en de woordtijden schuiven mee.
    komma = (van, tot, wordt): een klein rustje bij een komma wordt korter, dan praat hij door."""
    stap = HZ // 100
    stil = [max(map(abs, a[i:i + stap]), default=0) < 184 for i in range(0, len(a), stap)]
    uit, weg, i, vorig = array.array('h'), [], 0, 0
    while i < len(stil):
        j = i
        while j < len(stil) and stil[j] == stil[i]:
            j += 1
        lang = (j - i) / 100
        nieuw = wordt if lang > meer_dan else komma[2] if komma[0] < lang <= komma[1] else None
        if stil[i] and i and j < len(stil) and nieuw:
            k = int(nieuw * 50)                                          # evenveel stilte aan beide kanten laten staan
            uit += a[vorig:(i + k) * stap]
            vorig = (j - k) * stap
            weg.append((i / 100, (j - i - 2 * k) / 100))
        i = j
    uit += a[vorig:]
    return uit, [[t - sum(d for van, d in weg if t > van), d_, w] for t, d_, w in W]


def _luid_verschil(a):
    """Hoeveel dB dit stukje harder of zachter moet om even luid te zijn als de rest."""
    e = sorted(sum(x * x for x in a[i:i + 882]) / 882 for i in range(0, len(a) - 882, 882))
    hard = [x for x in e if x > .02 * e[int(.95 * (len(e) - 1))]] if e else []
    if not hard or sum(hard) <= 0:
        return 0.
    return LUID - 10 * math.log10(sum(hard) / len(hard) / 32768 ** 2)


def _even_luid(a):
    return max(-4., min(4., _luid_verschil(a)))                          # hooguit 4 dB


def _hoogtes(S, G):
    """Hoeveel halve tonen elk stuk hoger of lager ligt. Korte uitroepen gaan mee met hun buren, en de stap naar het volgende stuk blijft klein,
    anders lijkt het of er iemand anders praat."""
    if not GOLF:
        return [GEVOEL[g][1] * .05 for g in G]
    H = [HOOGTE.get(g, 0.) * VUUR for g in G]
    H = [h + ((len(s) % 5) - 2) * .4 * VUUR if g == 'feit' else h for h, s, g in zip(H, S, G)]  # gewone zinnen liggen ook niet allemaal even hoog
    for i, s in enumerate(S):
        buren = [H[k] for k in (i - 1, i + 1) if 0 <= k < len(S) and len(S[k].split()) > 3]
        if len(s.split()) <= 3 and buren:
            H[i] = .3 * H[i] + .7 * sum(buren) / len(buren)
    for i in range(1, len(H)):
        H[i] = max(H[i - 1] - 2.6, min(H[i - 1] + 2.6, H[i]))
    return H


def _in_een_adem(tts_python, delen, basis):
    """Spreekt alle stukken van een zin in één keer in, zodat het dezelfde man blijft, en knipt daarna bij de rusten.
    Geeft [(geluid, woorden), ...], of None als het niet lukt of de woorden niet precies kloppen; dan wordt elk stuk los ingesproken."""
    n = [sum(1 for w in d.split() if re.search(r'\w', w)) for d in delen]
    try:
        a, W = _inspreken(tts_python, ' '.join(delen), basis, 'feit', kort=False)
    except Exception as e:
        print('in een keer inspreken lukte niet:', e)
        return None
    if sum(n) != len(W) or not all(n):
        return None
    uit, van, k = [], 0, 0
    for i, m in enumerate(n):
        k += m
        tot = len(a)
        if i < len(n) - 1:                                               # knip in het stilste stukje tussen twee woorden
            p, q = int((W[k - 1][0] + .5 * W[k - 1][1]) * HZ), int((W[k][0] + .06) * HZ)
            stap = HZ // 100
            e = [max(map(abs, a[x:x + stap]), default=0) for x in range(p, max(p + 1, q), stap)]
            laag = [x < 184 for x in e]
            best, x = (0, 0), 0
            while x < len(laag):
                y = x
                while y < len(laag) and laag[y] == laag[x]:
                    y += 1
                if laag[x] and y - x > best[1] - best[0]:
                    best = (x, y)
                x = y
            if best[1] - best[0] < 4:                                    # geen echte rust: dan zou je de knip horen
                return None
            tot = p + (best[0] + best[1]) // 2 * stap
        b = a[van:tot]
        luid = [x for x in range(0, len(b), 32) if abs(b[x]) > 184]
        if not luid:
            return None
        i0, i1 = max(0, luid[0] - 220), min(len(b), luid[-1] + 900)
        t0 = (van + i0) / HZ
        uit.append(kortere_rust(b[i0:i1], [[max(0., t - t0), d, w] for t, d, w in W[k - m:k]]))
        van = tot
    return uit


def spreek(tts_python, tekst, wav, gevoel=None, sterkte=1, vast=(), wie='onkel'):
    """Spreekt een zin in als wav, zonder stilte voor en na, en geeft de woordtijden terug.
    gevoel: één naam uit GEVOEL voor de hele zin, een lijst met een naam per stuk, of None om zelf te kiezen.
    Een woord tussen *sterretjes* krijgt nadruk: hoger, iets langer en iets harder.
    vast: namen die letterlijk blijven, zoals de naam van het hotel of het gebied.
    wie: onkel, resi, poldi of wastl. Het gezin spreekt alleen met de nieuwe stemmaker (ONKEL_STEM=vrolijk)."""
    if wie != 'onkel' and not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'nieuwe_stem', f'{wie}.wav')):
        raise ValueError('onbekende spreker: ' + str(wie))
    if wie != 'onkel' and os.environ.get('ONKEL_STEM', '') != 'vrolijk':
        raise RuntimeError(f'{wie} heeft geen oude stem; zet ONKEL_STEM=vrolijk')
    if os.environ.get('ONKEL_STEM', '') == 'vrolijk':                    # de vaste stem sinds 24 december: gewoon Duits, precies zoals in de gekozen opname
        import nieuwe_stem
        return nieuwe_stem.spreek(lambda t, basis: _inspreken(tts_python, t, basis, 'feit', kort=False), steirisch(tekst, int(os.environ.get('ONKEL_STERKTE', '0')), vast), wav, kortere_rust, _luid_verschil, lettergrepen, 'vrolijk' if wie == 'onkel' else wie)
    S = stukken(tekst)
    G = [gevoel] * len(S) if isinstance(gevoel, str) else list(gevoel or [])
    G = [g if g in GEVOEL else raad(s) for s, g in zip(S, G + [None] * len(S))]
    S, G = voeg_samen(S, G)
    geluid, woorden, rusten = array.array('h'), [], []
    sterren = [re.sub(r'[()„“"]', '', steirisch(s, sterkte, vast)) for s in S]
    basis = f'{wav[:-4]}-deel'
    delen = _in_een_adem(tts_python, [x.replace('*', '') for x in sterren], basis) if voordracht and len(S) > 1 else None
    if voordracht and len(S) > 1:
        print('zin in één keer ingesproken' if delen else 'zin in losse stukken ingesproken', flush=True)
    hoogte = _hoogtes(S, G)
    for i, (s, g, ster) in enumerate(zip(S, G, sterren)):
        rekken = 1.
        if delen:
            a, W = delen[i]
            wil = 1 - (GEVOEL[g][0] - GEVOEL['feit'][0]) / 100 + rustiger(W, g) / 100 - (0 if g in ('spanning', 'gezellig', 'terzijde') else .08 * VUUR)
            rekken = max(.88, min(1.12, wil))
        else:
            kaal = ster.replace('*', '')
            a, W = _inspreken(tts_python, kaal, f'{basis}{i}', g)
            trager = rustiger(W, g)
            if trager:
                try:
                    a, W = _inspreken(tts_python, kaal, f'{basis}{i}', g, trager)
                except Exception as e:                                   # de eerste opname is ook goed genoeg
                    print('tweede opname lukte niet:', e)
        if voordracht:
            laatst = '…' if s.rstrip().endswith('...') else s.rstrip().rstrip('“"*)')[-1:]
            b, W = voordracht.draag_voor(a, HZ, g, W, laatst if i < len(S) - 1 or laatst == '…' else '', i / max(1, len(S) - 1), nadrukwoorden(ster, W), GROOT, ANKER, hoogte[i], rekken, VUUR)
            a = array.array('h', b.tobytes())
        k = 10 ** ((_even_luid(a) - ZACHTER.get(g, 0) + HARDER.get(g, 0) * VUUR) / 20)
        k = min(k, 31800 / max(1, max(map(abs, a))))                     # nooit kraken
        a = array.array('h', (int(x * k) for x in a))
        t0 = len(geluid) / HZ
        woorden += [[round(t0 + t, 4), round(d, 4), w] for t, d, w in W]
        geluid += a
        geluid += array.array('h', [0] * int(HZ * (rust_na(s, g, G[i + 1]) if i < len(S) - 1 else .05)))
        if i < len(S) - 1 and len(S[i + 1].split()) > 5:                 # voor een langer stuk haalt hij adem
            rusten.append((t0 + len(a) / HZ, len(geluid) / HZ))
    if klank:
        try:
            geluid = array.array('h', klank.maak_echt(geluid, HZ, rusten, zaad=len(tekst), vol=max(0., min(1., (.965 - GROOT) / .035))).tobytes())
        except Exception as e:                                           # dan maar zonder kamer en adem
            print('klank lukte niet:', e)
    with wave.open(wav, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(HZ)
        w.writeframes(geluid.tobytes())
    return woorden


if __name__ == '__main__':
    for z in sys.argv[1:]:
        for s in stukken(z):
            print(f'{raad(s):9} {steirisch(s)}')

"""Skiwoord van de dag met Onkel Wiener (story 1080x1920): een Oostenrijks skiwoord, wat het betekent en een voorbeeldzin.
Onkel Wiener spreekt Oostenrijks Duits; de Nederlandse vertaling staat als ondertiteling in beeld.

Gebruik (op de pc):
  python onkel_wiener_skiwoord.py --woord einkehrschwung --uit C:\\pad\\story-skiwoord-einkehrschwung.mp4 ^
      --beelden C:\\pad\\naar\\bg --muziek C:\\pad\\kit\\muziek ^
      --tts-python C:\\Users\\Robbert\\Tools\\edge-tts-venv\\Scripts\\python.exe
  --woord weglaten = het woord van vandaag (schuift elke dag een op);  --lijst toont alle woorden.
Nieuwe woorden: voeg een regel toe aan WOORDEN (beeld = bestand in de map bg).
"""
import datetime, os, random, sys
import ow_film

# sleutel: (woord, beeld, betekenis kort (kaart, NL), uitleg Duits (ballon/stem), uitleg NL (ondertitel),
#           Duitse voorbeeldzin, vertaling[, onderkant uitsnede 0-1])
WOORDEN = {
    'einkehrschwung': ('Einkehrschwung', 'huette-winter.png', 'de bocht naar de hut',
                       'Der schönste Schwung des Tages: direkt zur Hütte, auf eine gute Jause!',
                       'De mooiste bocht van de dag: recht naar de hut, voor iets lekkers!',
                       'Zeit für einen Einkehrschwung!', 'Tijd voor een stop bij de hut!'),
    'kaiserwetter': ('Kaiserwetter', 'skier-uitzicht.png', 'stralend blauw skiweer',
                     'Blauer Himmel und Sonne pur. Ein Wetter wie für den Kaiser!',
                     'Strakblauwe lucht en volop zon. Weer voor een keizer!',
                     'Heute ist Kaiserwetter!', 'Vandaag is het stralend weer!', 0.80),
    'mahlzeit': ('Mahlzeit!', 'schnitzel-terras.png', 'eet smakelijk!',
                 'Das sagt man zur Essenszeit zu allen in der Hütte. Guten Appetit!',
                 'Dat zeg je rond etenstijd tegen iedereen in de hut. Eet smakelijk!',
                 'Mahlzeit, alle zusammen!', 'Eet smakelijk allemaal!'),
    'sessellift': ('Sessellift', 'stoeltjeslift.png', 'de stoeltjeslift',
                   'Ein Sessel ist ein Stuhl. Hinsetzen und die Aussicht genießen!',
                   'Een Sessel is een stoel. Lekker zitten en genieten van het uitzicht!',
                   'Wir nehmen den Sessellift.', 'Wij nemen de stoeltjeslift.'),
    'pferdeschlitten': ('Pferdeschlitten', 'paardenslee.png', 'de paardenslee',
                        'Unter einer warmen Decke durch den Schnee. Romantischer geht es nicht!',
                        'Onder een warme deken door de sneeuw. Romantischer wordt het niet!',
                        'Eine Fahrt mit dem Pferdeschlitten.', 'Een ritje met de paardenslee.'),
    'talabfahrt': ('Talabfahrt', 'skiester-avondrood.png', 'de afdaling naar het dal',
                   'Die letzte Abfahrt des Tages: ganz hinunter bis ins Dorf!',
                   'De laatste afdaling van de dag: helemaal naar beneden tot in het dorp!',
                   'Die letzte Talabfahrt des Tages.', 'De laatste afdaling van de dag.'),
}

def main():
    ap = ow_film.argumenten(__doc__)
    ap.add_argument('--woord', help='sleutel uit WOORDEN; standaard het woord van vandaag')
    ap.add_argument('--beelden', default=os.path.join(ow_film.HERE, '..', 'bg'), help='map met de achtergrondbeelden')
    ap.add_argument('--lijst', action='store_true')
    if '--lijst' in sys.argv:
        print('\n'.join(WOORDEN)); return
    a = ap.parse_args()
    if a.seed is not None: random.seed(a.seed)
    sleutels = list(WOORDEN)
    sleutel = (a.woord or sleutels[datetime.date.today().toordinal() % len(sleutels)]).lower()
    woord, beeld, kort, uitleg, uitleg_nl, zin, vert, *rest = WOORDEN[sleutel]
    intro = random.choice([('Servus, Skifreunde! Zeit für das Skiwort des Tages!', 'Servus, skivrienden! Tijd voor het skiwoord van de dag!'),
                           ('Grüß euch! Hier ist der Onkel Wiener mit dem Skiwort des Tages!', 'Hallo allemaal! Hier is Onkel Wiener met het skiwoord van de dag!')])
    kaal = woord.rstrip('!')
    scenes = [
        dict(tekst=intro[0], nl=intro[1]),
        dict(tekst=f'Das Wort von heute: {woord}', spraak=f'Das Wort von heute: {kaal}!', nl=f'Het woord van vandaag: {woord}'),
        dict(tekst=uitleg, nl=uitleg_nl, kaart=dict(kop=woord, groot='= ' + kort)),
        dict(tekst=f'Sprich mir nach: „{zin}“', spraak=f'Sprich mir nach: {zin}', nl=f'Zeg me na: „{vert}”',
             kaart=dict(kop='Zeg maar na', groot=zin, onder=vert)),
        dict(tekst='Wieder was gelernt! Bis morgen. Tschüss!', nl='Weer wat geleerd! Tot morgen. Tschüss!'),
    ]
    cfg = dict(kicker='SKIWOORD VAN DE DAG', titel='Skiwoord met Onkel Wiener', bron='',
               paneel=dict(type='foto', beeld=os.path.join(a.beelden, beeld), woord=woord, woord_vanaf=1,
                           onderkant=rest[0] if rest else 0.985), scenes=scenes)
    ow_film.maak(cfg, a)

if __name__ == '__main__':
    main()

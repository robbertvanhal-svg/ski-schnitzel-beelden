"""Skiwoord van de dag met Onkel Wiener (story 1080x1920): een Oostenrijks skiwoord, wat het betekent en een voorbeeldzin.

Gebruik (op de pc):
  python onkel_wiener_skiwoord.py --woord einkehrschwung --uit C:\\pad\\story-skiwoord-einkehrschwung.mp4 ^
      --beelden C:\\pad\\naar\\bg --muziek C:\\pad\\kit\\muziek ^
      --tts-python C:\\Users\\Robbert\\Tools\\edge-tts-venv\\Scripts\\python.exe
  --woord weglaten = het woord van vandaag (schuift elke dag een op);  --lijst toont alle woorden.
Nieuwe woorden: voeg een regel toe aan WOORDEN (beeld = bestand in de map bg).
"""
import datetime, os, random, sys
import ow_film

# sleutel: (woord, beeld, betekenis kort (kaart), uitleg (ballon), Duitse voorbeeldzin, vertaling[, onderkant uitsnede 0-1])
WOORDEN = {
    'einkehrschwung': ('Einkehrschwung', 'huette-winter.png', 'de bocht naar de hut',
                       'De mooiste bocht van de dag: die naar de hut, voor iets lekkers!',
                       'Zeit für einen Einkehrschwung!', 'Tijd voor een stop bij de hut!'),
    'kaiserwetter': ('Kaiserwetter', 'skier-uitzicht.png', 'stralend blauw skiweer',
                     'Strakblauwe lucht en volop zon. Weer voor een keizer!',
                     'Heute ist Kaiserwetter!', 'Vandaag is het stralend weer!', 0.80),
    'mahlzeit': ('Mahlzeit!', 'schnitzel-terras.png', 'eet smakelijk!',
                 'Dat roep je rond etenstijd tegen iedereen in de hut. Eet smakelijk!',
                 'Mahlzeit, alle zusammen!', 'Eet smakelijk allemaal!'),
    'sessellift': ('Sessellift', 'stoeltjeslift.png', 'de stoeltjeslift',
                   'Sessel betekent stoel. Lekker zitten en genieten van het uitzicht!',
                   'Wir nehmen den Sessellift.', 'Wij nemen de stoeltjeslift.'),
    'pferdeschlitten': ('Pferdeschlitten', 'paardenslee.png', 'de paardenslee',
                        'Onder een warme deken door de sneeuw. Romantischer wordt het niet!',
                        'Eine Fahrt mit dem Pferdeschlitten.', 'Een ritje met de paardenslee.'),
    'talabfahrt': ('Talabfahrt', 'skiester-avondrood.png', 'de afdaling naar het dal',
                   'De laatste run van de dag: helemaal terug naar het dorp!',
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
    woord, beeld, kort, uitleg, zin, vert, *rest = WOORDEN[sleutel]
    intro = random.choice(['Servus, Skifreunde! Tijd voor het skiwoord van de dag!',
                           'Grüß Gott! Onkel Wiener hier, met het skiwoord van de dag!'])
    kaal = woord.rstrip('!')
    scenes = [
        dict(tekst=intro),
        dict(tekst=f'Het woord van vandaag is: {woord}', spraak=f'Het woord van vandaag is: {kaal}!'),
        dict(tekst=uitleg, kaart=dict(kop=woord, groot='= ' + kort)),
        dict(tekst=f'Zeg maar na: „{zin}”', spraak=f'Zeg maar na: {zin}',
             kaart=dict(kop='Zeg maar na', groot=zin, onder=vert)),
        dict(tekst='Zo, weer wat geleerd! Tot morgen. Tschüss!'),
    ]
    cfg = dict(kicker='SKIWOORD VAN DE DAG', titel='Skiwoord met Onkel Wiener', bron='',
               paneel=dict(type='foto', beeld=os.path.join(a.beelden, beeld), woord=woord, woord_vanaf=1,
                           onderkant=rest[0] if rest else 0.985), scenes=scenes)
    ow_film.maak(cfg, a)

if __name__ == '__main__':
    main()

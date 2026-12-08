"""Zet de filmpjes van de dag klaar in de map klaar/ (vaste bestandsnamen) voor het project Oostenrijk skinieuws.

  python klaarzetten.py            -> klaar/weer-vandaag.mp4, klaar/weer-morgen.mp4 en klaar/overzicht.json
overzicht.json bevat per filmpje de datum, de link, de genoemde gebieden, de Nederlandse tekst en een voorstel
voor het bijschrift. Een filmpje dat niet lukt (bijv. te weinig weerbronnen) wordt overgeslagen en als fout vermeld;
het oude bestand van die soort wordt dan verwijderd, zodat er nooit een verouderd weerbericht klaarstaat.
"""
import datetime, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
KLAAR = os.path.join(HERE, '..', 'klaar')
BASIS = 'https://raw.githubusercontent.com/robbertvanhal-svg/ski-schnitzel-beelden/claude/festive-dirac-556eeg/klaar/'

def main():
    os.makedirs(KLAAR, exist_ok=True)
    nu = datetime.date.today(); uit = dict(gemaakt=datetime.datetime.now().isoformat(timespec='minutes'), filmpjes=[], fouten=[])
    for soort, dag in (('vandaag', nu), ('morgen', nu + datetime.timedelta(days=1))):
        naam = f'weer-{soort}'; mp4 = os.path.join(KLAAR, naam + '.mp4'); js = os.path.join(KLAAR, naam + '.json')
        for f in (mp4, js):
            if os.path.exists(f): os.remove(f)
        r = subprocess.run([sys.executable, os.path.join(HERE, 'onkel_wiener_weer.py'), '--dag', dag.isoformat(), '--uit', mp4,
                            '--muziek', os.path.join(HERE, '..', 'muziek')], capture_output=True, text=True)
        print(r.stdout[-3000:], r.stderr[-1500:])
        if r.returncode != 0 or not os.path.exists(mp4):
            uit['fouten'].append(dict(soort=naam, dag=dag.isoformat(), fout=(r.stderr or r.stdout).strip().splitlines()[-1:] or ['onbekend']))
            continue
        c = json.load(open(js, encoding='utf-8'))
        regels = c['ondertitels'][1:-1]
        kop = f"Bergweer voor {'morgen' if soort == 'morgen' else 'vandaag'}, {c['datum'].lower()}"
        uit['filmpjes'].append(dict(
            soort=naam, dag=dag.isoformat(), link=BASIS + naam + '.mp4', formaat='1080x1920, reel en story',
            gebieden=[g['naam'] for g in c['gebieden']], tekst=regels, bronnen=c['bron'],
            bijschrift=kop + ' met Onkel Wiener ⛷️\n\n' + '\n'.join('• ' + t for t in regels) + f"\n\nBron: {c['bron']}",
            onzeker=[g['naam'] for g in c.get('controle', []) if g.get('onzeker')]))
    json.dump(uit, open(os.path.join(KLAAR, 'overzicht.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('klaar:', [f['soort'] for f in uit['filmpjes']], 'fouten:', uit['fouten'])
    sys.exit(1 if uit['fouten'] else 0)

if __name__ == '__main__':
    main()

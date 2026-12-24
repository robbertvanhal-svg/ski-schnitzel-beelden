"""Leest een draaiboek na voordat het wordt ingesproken: zit er gevoel in, is het niet te lang, en eindigt het goed?

    python leesproef.py film.json          de zinnen komen uit "tekst" van de stemmen
    python leesproef.py "Zin een" "Zin twee"

In een ander script: tips = leesproef.nalezen(zinnen). Een lege lijst is goed. Het zijn tips, geen fouten: een film gaat er nooit op stuk."""
import json
import re
import sys

import stem

UITROEPEN = r'\b(jo mei|na servas|herrlich|des is wos|das ist was|geh weida)\b'
ALGEMEEN = r'\b(entdecken sie|erleben sie|unvergesslich\w*|traumhaft\w*|einzigartig\w*|perfekt\w*|willkommen in der welt|nicht nur\b.*\bsondern auch)\b'

GROET = r'^\W*(servus|hallo|griaß enk|grüß euch|grüß gott|guten morgen)\b[^.!?…]*[.!?…]?'
OMWEG = r'\b(skinachrichten|neuigkeiten|nachrichten) aus österreich\b|\bhier ist (der )?onkel wiener\b|\bheute (geht es um|sprechen wir über)\b'


def nalezen(zinnen):
    """Tips bij een lijst Duitse zinnen, in de volgorde van de film."""
    zinnen = [z.strip() for z in zinnen if z and z.strip()]
    if not zinnen:
        return ['er staat geen tekst in het draaiboek']
    S = [(i, s) for i, z in enumerate(zinnen, 1) for s in stem.stukken(z)]
    G, tips = [stem.raad(s) for _, s in S], []
    for i, s in S:
        n = len(re.findall(r'\w+', s))
        if n > 24:
            tips.append(f'zin {i} heeft {n} woorden achter elkaar; knip hem in tweeën')
        if re.search(ALGEMEEN, s, re.I):
            tips.append(f'zin {i} klinkt als reclame; zeg het zoals iemand aan de stamtafel')
    if len(S) > 4 and len(set(G)) < 4:
        tips.append(f'weinig afwisseling in gevoel ({", ".join(sorted(set(G)))}); voeg een vraag, een geheimpje tussen haakjes of een nagedaan zinnetje tussen „ en “ toe')
    kort = sum(len(re.findall(r'\w+', s)) < 7 for _, s in S)
    if len(S) > 5 and kort > .6 * len(S):
        tips.append(f'{kort} van de {len(S)} stukken zijn heel kort, dan hakkelt hij; verbind ze met und, weil, aber of und dann, en laat er één kort landen')
    for a in range(len(G) - 2):
        if G[a] == G[a + 1] == G[a + 2]:
            tips.append(f'drie stukken achter elkaar met hetzelfde gevoel ({G[a]}), vanaf zin {S[a][0]}')
            break
    uitroep = sum(s.endswith('!') for _, s in S)
    if len(S) > 4 and uitroep > .6 * len(S):
        tips.append(f'{uitroep} van de {len(S)} stukken eindigen op een uitroepteken; dan valt er geen enkele meer op')
    kreten = [k.lower() for z in zinnen for k in re.findall(UITROEPEN, z, re.I)]
    if len(kreten) > max(1, len(zinnen) / 2):
        tips.append(f'{len(kreten)} uitroepen zoals Jo mei; hooguit één per twee zinnen')
    if len(kreten) != len(set(kreten)):
        tips.append('dezelfde uitroep komt twee keer voor')
    if len(S) > 4 and not any('?' in s for _, s in S):
        tips.append('hij vraagt de kijker niets; een vraag geeft vanzelf een spanningspauze')
    kern = re.sub(GROET, '', zinnen[0], count=1, flags=re.I).strip()                # wat hij na het groeten zegt
    if len(zinnen) > 2 and (re.search(OMWEG, zinnen[0], re.I) or not kern and not re.search(r'\d|[?]', zinnen[0])):
        tips.append('de eerste zin heeft nog geen nieuws; groet kort en begin meteen met het leukste feit of een vraag, want kijkers beslissen in de eerste seconden')
    if not re.search(r'tschüss\W*$', zinnen[-1], re.I):
        tips.insert(0, 'LET OP: de laatste zin eindigt niet op Tschüss!')
    return tips


if __name__ == '__main__':
    if len(sys.argv) == 2 and sys.argv[1].endswith('.json'):
        with open(sys.argv[1], encoding='utf-8') as f:
            lagen = json.load(f).get('lagen', [])
        Z = [z.get('tekst') for l in lagen if l.get('soort') == 'onkel' for z in ([l['stem']] if isinstance(l.get('stem'), dict) else l.get('stem') or []) if isinstance(z, dict)]
    else:
        Z = sys.argv[1:]
    print('\n'.join('- ' + t for t in nalezen(Z)) or 'geen opmerkingen')

"""Vangnet: elke film begint met "Hawidere!", ook als het draaiboek dat vergat.

    import begroet
    begroet.begin('Servus! Wisst ihr, wo ...?', 'Hallo! Weten jullie waar ...?')
    # {'de': 'Hawidere! Wisst ihr, wo ...?', 'nl': 'Goeiedag! Weten jullie waar ...?', 'erbij': False}

"erbij" is True als er een stukje zin vooraan bij kwam; zet dan ook 'groet' vooraan in een lijst met een gevoel per stuk.
Alleen de eerste zin van de film hierdoor halen, vóór het inspreken. Begint die al goed, dan blijft hij precies zoals hij was."""
import re

DE = r'servus|hallo|grüß gott|griaß di|griaß enk|grüß euch|grüß dich|guten morgen|guten tag|moin|habe die ehre|hab(?:e|i)dere|hawedere|habediehre'
NL = r'hallo|hoi|dag|servus|goedemorgen|goedendag|goeiedag|goeiemorgen|welkom'
# een groet telt alleen als hij los staat (Servus! / Servus, Skifreunde!), niet als begin van een gewone zin
_groet = lambda woorden: re.compile(rf'^\W*(?:na\s+)?(?:{woorden})(?=\s*[!,.…])', re.I)
_AL = re.compile(r'^\W*hawidere\b', re.I)


def begin(de, nl):
    de, nl = de.strip(), nl.strip()
    de = re.sub(r'^\W*na\s+hawidere\b', 'Hawidere', de, flags=re.I)      # de uitroep wordt de groet
    erbij = False
    if not _AL.match(de):
        nieuw, n = _groet(DE).subn('Hawidere', de)
        erbij = not n
        de = nieuw if n else 'Hawidere! ' + de
    nieuw, n = _groet(NL).subn('Goeiedag', nl)
    nl = nieuw if n else 'Goeiedag! ' + nl
    return {'de': de, 'nl': nl, 'erbij': erbij}

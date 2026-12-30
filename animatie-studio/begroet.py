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


_GRIASS = r"gr(?:ia|üa|ie|i|ü)(?:ß|ss|s)\s*(?:di|dich|enk|eich|euch|eng|god|gott)\b(?:\s+(?:mitananda|miteinander|beinand|beinander|alle|olle))?"


def zonder_griass(de):
    """Laat "Griaß di" (ook Griaß enk, Grüß euch, Grüß Gott) weg: de stem spreekt het niet goed uit (30 december 2026). De rest van de zin blijft staan."""
    if not re.search(rf'\b{_GRIASS}', de, re.I):
        return de
    uit = re.sub(rf'(?:\s*[,–-])?\s*\bund\s+{_GRIASS}', '', de, flags=re.I)                       # "Hawidere und griaß di!"
    uit = re.sub(rf'(^|[.!?…]\s*|:\s*)[„"»]?{_GRIASS}\s*[,.!?…]*\s*', r'\1', uit, flags=re.I)       # vooraan in een zin, met het leesteken erna
    uit = re.sub(rf'\s*,?\s*\b{_GRIASS}', '', uit, flags=re.I).strip()
    uit = re.sub(r'(^|[.!?…]\s+)([a-zäöü])', lambda m: m.group(1) + m.group(2).upper(), uit) if uit[:1] != de.strip()[:1] else uit
    return uit if re.search(r'\w', uit) else 'Servus!'


def begin(de, nl):
    de, nl = de.strip(), nl.strip()
    if not _groet(DE).match(de) or _AL.match(de):                      # staat hij vooraan, dan wordt hij hieronder Hawidere
        de = zonder_griass(de)
    de = re.sub(r'^\W*na\s+hawidere\b', 'Hawidere', de, flags=re.I)      # de uitroep wordt de groet
    erbij = False
    if not _AL.match(de):
        nieuw, n = _groet(DE).subn('Hawidere', de)
        erbij = not n
        de = nieuw if n else 'Hawidere! ' + de
    nieuw, n = _groet(NL).subn('Goeiedag', nl)
    nl = nieuw if n else 'Goeiedag! ' + nl
    return {'de': de, 'nl': nl, 'erbij': erbij}

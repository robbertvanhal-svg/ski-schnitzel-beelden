"""Staan er twee zinnen in één ondertitel, dan verschijnt de tweede pas als Onkel hem zegt: de lezer is hem niet voor, en een grapje blijft een verrassing.

Het moment komt uit de woordtijden van de stem. Alleen als het Duits en het Nederlands evenveel zinnen hebben. Aan zodra er een "opkomst" in het
json-bestand staat; "perzin": false zet het uit."""
import naast
import stem

KORT, LANG = 12, 1.1                       # een stukje van minder letters ("Goeiedag!") blijft bij zijn buur; elk stuk staat minstens zo lang (seconden) in beeld


def _begin(z, W, S, k):
    """Seconde waarop zin k begint: bij het woord dat daar ongeveer hoort, en precies na de langste stilte in de buurt."""
    telt = [len(s.split()) for s in S]
    i = round(sum(telt[:k]) * len(W) / sum(telt))
    buurt = [j for j in range(max(1, i - 2), min(len(W), i + 3))]
    if not buurt:
        return None
    j = max(buurt, key=lambda j: W[j][0] - W[j - 1][0] - W[j - 1][1] - .04 * abs(j - i))
    return z.get('van', 0) + W[j][0] - .08


def _knip(o, z, W):
    S, N = stem.stukken(z['tekst']), stem.stukken(o['tekst'])
    if len(S) != len(N) or len(N) < 2:
        return [o]
    eind = o.get('tot') or z.get('van', 0) + W[-1][0] + W[-1][1]
    delen = [[N[0], o.get('van', 0)]]
    for k in range(1, len(N)):
        t = _begin(z, W, S, k)
        if t is None or len(delen[-1][0]) < KORT or len(N[k]) < KORT or N[k][0] == '(' or t - delen[-1][1] < LANG or eind - t < LANG:
            delen[-1][0] += ' ' + N[k]
        else:
            delen.append([N[k], t])
    if len(delen) < 2:
        return [o]
    ends = [d[1] for d in delen[1:]] + [o.get('tot')]
    return [{**o, 'tekst': d[0], 'van': round(d[1], 3), **({'tot': round(e, 3)} if e is not None else {})} for d, e in zip(delen, ends)]


def _maat(l, W):
    """Was de hele zin kleiner gezet om één lang woord, dan mag een stuk zonder dat woord weer gewoon groot."""
    if l.get('grootte') in (*naast.MATEN, naast.KLEIN) and 'x' in l:
        l['grootte'] = next((m for m in naast.MATEN if naast._past(l['tekst'], int(m * W), l['breedte'] * W)), l['grootte'])
    return l


def plan(spec, woorden):
    if not spec.get('opkomst') or spec.get('perzin') is False:
        return spec
    Z = [(z, woorden(z)) for l in spec.get('lagen', []) if l['soort'] == 'onkel' for z in (l.get('stem') or []) if isinstance(z, dict) and z.get('tekst')]
    Z = [(z, W) for z, W in Z if W]
    for s in [spec] + [d[1] for d in spec.get('_decors', [])]:
        nieuw = []
        for l in s.get('lagen', []):
            paar = next(((z, W) for z, W in Z if abs(l.get('van', 0) - z.get('van', 0)) < .2), None) if l['soort'] == 'ondertitel' else None
            D = _knip(l, *paar) if paar and '_buiten_clip' not in l else [l]
            nieuw += [_maat(d, spec['_maat'][0]) for d in D] if len(D) > 1 else D
        s['lagen'] = nieuw
    return spec

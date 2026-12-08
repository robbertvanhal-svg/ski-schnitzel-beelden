"""Bergweer uit meerdere onafhankelijke bronnen, met een controle of ze het eens zijn.

Bronnen (allemaal gratis, zonder sleutel):
  1. Open-Meteo: vier losse weermodellen - ICON (DWD, Duitsland), IFS (ECMWF), AROME/ARPEGE (Météo-France), GFS (NOAA),
     temperatuur omgerekend naar de opgegeven hoogte.
  2. MET Norway (api.met.no, locationforecast): temperatuur op de opgegeven hoogte, bewolking en neerslag per uur.
  3. GeoSphere Austria (de Oostenrijkse weerdienst, model op 1 km): zonuren en neerslag. Het rastervak ligt lager dan de
     bergtop: de temperatuur telt daarom niet mee en sneeuw wordt uit de neerslag en de bergtemperatuur berekend.

Per gebied wordt de mediaan van alle bronnen genomen. Als de bronnen elkaar duidelijk tegenspreken krijgt het gebied
'onzeker' en formuleert het weerbericht voorzichtiger. Een bron die niet antwoordt wordt overgeslagen (minimaal 3 metingen nodig).
"""
import datetime, json, statistics, time, urllib.request

UA = 'bergweer-script/1.0'
OM_MODELLEN = [('icon_seamless', 'ICON'), ('ecmwf_ifs025', 'ECMWF'), ('meteofrance_seamless', 'Météo-France'), ('gfs_seamless', 'GFS')]
MM_NAAR_CM = 0.7            # verse sneeuw per mm neerslag (zoals Open-Meteo rekent)
DAGLICHT = (8, 16)          # uren (lokale tijd) waarover bewolking naar zonuren wordt omgerekend

def _get(url, pogingen=3):
    for k in range(pogingen):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=40))
        except Exception:
            if k == pogingen - 1: raise
            time.sleep(4 * (k + 1))

def _open_meteo(gebieden, dag):
    lat, lon, el = [], [], []
    for g in gebieden:
        lat += [g['lat']] * 2; lon += [g['lon']] * 2; el += [g['berg_m'], g['dal_m']]
    url = ('https://api.open-meteo.com/v1/forecast?latitude=' + ','.join(map(str, lat)) + '&longitude=' + ','.join(map(str, lon)) +
           '&elevation=' + ','.join(map(str, el)) + '&daily=temperature_2m_max,snowfall_sum,sunshine_duration,precipitation_sum'
           '&timezone=Europe%2FVienna&forecast_days=4&models=' + ','.join(m for m, _ in OM_MODELLEN))
    data = _get(url)
    uit = []
    for i, g in enumerate(gebieden):
        b, d = data[2 * i]['daily'], data[2 * i + 1]['daily']; k = b['time'].index(dag.isoformat()); r = {}
        for m, naam in OM_MODELLEN:
            if b.get(f'temperature_2m_max_{m}', [None] * 9)[k] is None: continue
            r[naam] = dict(berg=b[f'temperature_2m_max_{m}'][k], dal=d[f'temperature_2m_max_{m}'][k],
                           sneeuw=b[f'snowfall_sum_{m}'][k],
                           zon=None if m == 'gfs_seamless' else (b[f'sunshine_duration_{m}'][k] or 0) / 3600,   # GFS-zonuren zijn onbetrouwbaar (vol zon bij sneeuwval)
                           neerslag=b[f'precipitation_sum_{m}'][k])
        uit.append(r)
    return uit

def _met_norway(gebieden, dag):
    uit = []
    for g in gebieden:
        r = {}
        for soort, hoogte in (('berg', g['berg_m']), ('dal', g['dal_m'])):
            d = _get(f"https://api.met.no/weatherapi/locationforecast/2.0/compact?lat={g['lat']:.4f}&lon={g['lon']:.4f}&altitude={hoogte}")
            temps, wolk, neer = [], [], 0.0
            for ts in d['properties']['timeseries']:
                lok = datetime.datetime.fromisoformat(ts['time'].replace('Z', '+00:00')) + datetime.timedelta(hours=1)   # CET
                if lok.date() != dag: continue
                det = ts['data']['instant']['details']; temps.append(det['air_temperature'])
                if DAGLICHT[0] <= lok.hour < DAGLICHT[1]: wolk.append(det.get('cloud_area_fraction', 100))
                n1 = ts['data'].get('next_1_hours')
                if n1: neer += n1['details'].get('precipitation_amount', 0)
                elif 'next_6_hours' in ts['data'] and lok.hour % 6 == 1: neer += ts['data']['next_6_hours']['details'].get('precipitation_amount', 0)
            if len(temps) < 4: raise ValueError('MET Norway: te weinig uren voor ' + dag.isoformat())
            r[soort] = max(temps)
            if soort == 'berg':
                r['zon'] = (1 - statistics.mean(wolk) / 100) * (DAGLICHT[1] - DAGLICHT[0]) if wolk else None
                r['neerslag'] = neer; r['sneeuw'] = neer * MM_NAAR_CM if max(temps) <= 1 else 0.0
        uit.append({'MET Norway': r})
    return uit

def _geosphere(gebieden, dag):
    url = ('https://dataset.api.hub.geosphere.at/v1/timeseries/forecast/nwp-v2-1h-1km?parameters=sf&parameters=sund&parameters=tp'
           + ''.join(f"&lat_lon={g['lat']},{g['lon']}" for g in gebieden) + '&output_format=geojson')
    d = _get(url)
    idx = [i for i, t in enumerate(d['timestamps'])
           if (datetime.datetime.fromisoformat(t) + datetime.timedelta(hours=1) - datetime.timedelta(minutes=1)).date() == dag]
    if len(idx) < 15: raise ValueError('GeoSphere: de dag valt (grotendeels) buiten de modelrun')   # vandaag: vanaf de ochtend
    uit = []
    for f in d['features']:
        p = f['properties']['parameters']; som = lambda n: sum((p[n]['data'][i] or 0) for i in idx)
        uit.append({'GeoSphere': dict(zon=som('sund') / 3600, neerslag=som('tp'))})        # sneeuw: zie haal()
    return uit

def haal(gebieden, dag, log=print):
    """gebieden: [{naam, lat, lon, berg_m, dal_m, ...}] -> zelfde lijst aangevuld met berg, dal, sneeuw_cm, zon_uur,
    icoon, onzeker, bronnen (alle losse waarden) en per gebied het aantal bronnen. Geeft ook de lijst gebruikte bronnen."""
    per = [dict() for _ in gebieden]; gebruikt = []
    for naam, fn in (('Open-Meteo', _open_meteo), ('MET Norway', _met_norway), ('GeoSphere', _geosphere)):
        try:
            for doel, r in zip(per, fn(gebieden, dag)): doel.update(r)
            gebruikt.append(naam)
        except Exception as e:
            log(f'  ! bron {naam} overgeslagen: {e}')
    if not gebruikt: raise SystemExit('Geen enkele weerbron gaf cijfers. Probeer het later opnieuw.')
    med = statistics.median; uit = []
    for g, br in zip(gebieden, per):
        tb0 = [v['berg'] for v in br.values() if v.get('berg') is not None]
        if 'GeoSphere' in br and tb0:      # het GeoSphere-raster ligt lager dan de top: reken de neerslag om met de bergtemperatuur
            br['GeoSphere']['sneeuw'] = br['GeoSphere']['neerslag'] * MM_NAAR_CM if statistics.median(tb0) <= 1 else 0.0
        def vals(k): return [v[k] for v in br.values() if v.get(k) is not None]
        tb, td, sn, zo, ne = vals('berg'), vals('dal'), vals('sneeuw'), vals('zon'), vals('neerslag')
        if len(tb) < 3 or len(sn) < 3: raise SystemExit(f"Te weinig bronnen voor {g['naam']} ({len(tb)}); geen betrouwbaar weerbericht.")
        r = dict(g, berg=round(med(tb)), dal=round(med(td)), sneeuw_cm=round(med(sn)), zon_uur=round(med(zo)), bronnen=br, n=len(sn))
        nat = sum(1 for v in ne if v >= 1.0)
        if r['sneeuw_cm'] >= 1: ic = 'sneeuw'
        elif med(ne) >= 1.0 and med(tb) > 1: ic = 'regen'
        elif med(zo) >= 5.5: ic = 'zon'
        elif med(zo) >= 2.5: ic = 'zonwolk'
        else: ic = 'wolk'
        waarom = []
        if max(tb) - min(tb) > 5: waarom.append(f'temperatuur {min(tb):.0f} tot {max(tb):.0f}°')
        if min(sn) < 0.5 and max(sn) >= 3 and 2 <= sum(1 for v in sn if v >= 1) <= len(sn) - 2: waarom.append(f'sneeuw 0 tot {max(sn):.0f} cm')
        if ic in ('zon', 'wolk') and max(zo) - min(zo) >= 5 and 2 <= sum(1 for v in zo if v >= 4) <= len(zo) - 2:
            waarom.append(f'zon {min(zo):.0f} tot {max(zo):.0f} uur'); ic = 'zonwolk'      # oneens over zon: wisselend
        r['kans_neerslag'] = ic not in ('sneeuw', 'regen') and nat >= 2                # minderheid verwacht neerslag
        r['icoon'] = ic; r['onzeker'] = waarom
        uit.append(r)
    log(f"Bergweer {dag.isoformat()} - bronnen: {', '.join(gebruikt)}")
    for r in uit:
        log(f"  {r['naam']:<11} berg {r['berg']:>3}° dal {r['dal']:>3}°  sneeuw {r['sneeuw_cm']:>2} cm  zon {r['zon_uur']} u  -> {r['icoon']}"
            + (f"  ONZEKER: {'; '.join(r['onzeker'])}" if r['onzeker'] else '') + ('  (kans op neerslag)' if r['kans_neerslag'] else ''))
        for b, v in r['bronnen'].items():
            log('      ' + f'{b:<13}' + '  '.join(f'{k} {v[k]:.1f}' for k in ('berg', 'dal', 'sneeuw', 'zon', 'neerslag') if v.get(k) is not None))
    return uit, gebruikt

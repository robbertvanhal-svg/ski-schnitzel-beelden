"""Spreekt een zin in met edge-tts en bewaart ook de woordtijden (voor de mondanimatie).
Gebruik: python tts.py --voice de-AT-JonasNeural --text "Servus!" --mp3 uit.mp3 --json uit.json [--rate +4%] [--volume +10%]
Draait met de Python waarin edge-tts staat (--tts-python van de filmscripts)."""
import argparse, asyncio, json, os

NORMAAL = 'audio-24khz-48kbitrate-mono-mp3'


def betere_kwaliteit(formaat):
    """edge-tts vraagt altijd om 48 kbit. Hiermee vraagt hij om een ander formaat, zonder het pakket te veranderen."""
    import aiohttp
    echt = aiohttp.ClientWebSocketResponse.send_str
    async def send_str(self, data, *a, **k):
        return await echt(self, data.replace(NORMAAL, formaat), *a, **k)
    aiohttp.ClientWebSocketResponse.send_str = send_str
    return lambda: setattr(aiohttp.ClientWebSocketResponse, 'send_str', echt)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--voice', required=True); ap.add_argument('--text', required=True)
    ap.add_argument('--mp3', required=True); ap.add_argument('--json', required=True)
    ap.add_argument('--rate', default='+0%'); ap.add_argument('--volume', default='+0%'); ap.add_argument('--pitch', default='+0Hz')
    a = ap.parse_args()
    ca = os.environ.get('SSL_CERT_FILE') or os.environ.get('REQUESTS_CA_BUNDLE')
    if ca and os.path.exists(ca):                      # achter een proxy met eigen certificaat: dat bestand vertrouwen
        import certifi; certifi.where = lambda: ca
    import edge_tts
    proxy = os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')
    async def run():
        kw = dict(rate=a.rate, volume=a.volume, pitch=a.pitch, proxy=proxy)
        try: com = edge_tts.Communicate(a.text, a.voice, boundary='WordBoundary', **kw)
        except TypeError: com = edge_tts.Communicate(a.text, a.voice, **kw)          # oudere edge-tts
        woorden = []
        with open(a.mp3, 'wb') as f:
            async for ch in com.stream():
                if ch['type'] == 'audio': f.write(ch['data'])
                elif ch['type'] == 'WordBoundary':
                    woorden.append([ch['offset'] / 1e7, ch['duration'] / 1e7, ch['text']])
        json.dump(woorden, open(a.json, 'w', encoding='utf-8'), ensure_ascii=False)
    formaat = os.environ.get('ONKEL_TTS_FORMAAT')       # bijvoorbeeld audio-24khz-96kbitrate-mono-mp3
    if formaat and formaat != NORMAAL:
        terug = betere_kwaliteit(formaat)
        try:
            asyncio.run(run())
            if os.path.getsize(a.mp3) > 1000:
                return
        except Exception as e:
            print('betere kwaliteit lukte niet, gewone dan:', e)
        terug()
    asyncio.run(run())

if __name__ == '__main__':
    main()

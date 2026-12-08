"""Gemini TTS (Google AI Studio, free tier) — human-like narration. Runs in GitHub Actions (needs secret GEMINI_API_KEY);
the WAVs come back as a release (gemini-N). Docs: ai.google.dev/gemini-api/docs/speech-generation (Interactions API).

  python3 gemini_tts.py samples [Voice …]   → assets/gemini/samples/<voice>_<lang>.wav (voice audition on #186's script)
  episode "voice": "gemini"                 → voice.py calls Take(): the WHOLE English script in ONE request (free-tier
                                              friendly, natural flow between lines), cut into the lines with Whisper word
                                              timestamps, sped up to the target pace. Dubs stay on dub.py's voices.
  episode flags: gemini_voice (default Charon), gemini_style (delivery prompt), gemini_wpm (target pace, default 185)

Output: WAV 24 kHz mono 16-bit. Free tier: 3 requests/minute, 10 requests/day (aistudio.google.com/rate-limit, Oct 2026) and
free-tier prompts may be used by Google to improve its products (our scripts are public anyway).
"""
import base64, hashlib, json, os, subprocess, sys, time, urllib.error, urllib.request

MODEL = os.environ.get('GEMINI_TTS_MODEL', 'gemini-3.8-flash-tts')
STYLE = ('Engaging documentary narrator for a short science video: curious, warm and confident, '
         'natural conversational pace with a little energy, clear emphasis on numbers, not robotic')
OUT = 'assets/gemini'


def synth(text, voice, dst, style=STYLE):
    # text may be a list of (line, style): one text item per line, each with its own delivery (whispering, panicked …), same voice
    items = [(text, style)] if isinstance(text, str) else text
    body = {'model': MODEL,
            'input': [{'type': 'user_input', 'content': [{'type': 'text', 'text': t, 'annotations': [{'type': 'speech_metadata', 'style': st or style}]} for t, st in items]}],
            'response_format': {'type': 'audio'},
            'generation_config': {'speech_config': [{'voice': voice}]}}
    req = urllib.request.Request('https://generativelanguage.googleapis.com/v1beta/interactions', data=json.dumps(body).encode(),
                                 headers={'Content-Type': 'application/json', 'x-goog-api-key': os.environ['GEMINI_API_KEY']})
    # free tier (Oct 2026): 3 requests/minute, 10 requests/day per project. A daily-quota 429 stops at once (nothing is retried);
    # a per-minute 429 waits for the next minute; 500/503 ("high demand") is retried once — each retry may count against the day.
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=180) as r: res = json.load(r); break
        except urllib.error.HTTPError as ex:
            msg = ex.read().decode(errors='replace')[:600]
            if ex.code == 429 and 'PerDay' not in msg and attempt < 3: print('  429 per-minute limit, waiting 65 s', flush=True); time.sleep(65); continue
            if ex.code in (500, 503) and attempt == 0: print(f'  {ex.code}, one retry in 60 s', flush=True); time.sleep(60); continue
            sys.exit(f'Gemini TTS error {ex.code}' + (' — FREE DAILY LIMIT (10/day) used up, resets at midnight Pacific time (09:00 Berlin)' if 'PerDay' in msg else '') + f': {msg[:300]}')
    audio = [b for s in res.get('steps', []) if s.get('type') == 'model_output' for b in s.get('content', []) if b.get('type') == 'audio']
    if not audio: sys.exit('Gemini TTS: no audio in the response: ' + json.dumps(res)[:300])
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, 'wb').write(base64.b64decode(audio[-1]['data']))    # unary output is a complete WAV file


def segments_tts(E):
    """what Gemini is asked to say: a segment's "tts" (the line with inline vocal tags like <whispers>, <breath>, <gasp>, <short pause>) or its plain text"""
    segs = list(E.get('vo_open', [])) + [v for sc in E['scenes'] for v in sc.get('vo', [])] + list(E.get('vo_outro', []))
    return [s.get('tts', s['text']) for s in segs]


def segments_style(E):
    """per-line delivery ("style" on a segment), None where the episode style applies"""
    segs = list(E.get('vo_open', [])) + [v for sc in E['scenes'] for v in sc.get('vo', [])] + list(E.get('vo_outro', []))
    return [s.get('style') for s in segs]


def segments(E):
    """narrated lines in voice.py's order: opener, scenes, explicit outro (voice.py's default outro is never shown → not spoken)"""
    return ([s['text'] for s in E.get('vo_open', [])] + [v['text'] for sc in E['scenes'] for v in sc.get('vo', [])]
            + [s['text'] for s in E.get('vo_outro', [])])


def tag(E):
    return f"gemini|{MODEL}|{E.get('gemini_voice', 'Charon')}|{E.get('gemini_style', STYLE)}|{E.get('gemini_wpm', 185)}"


class Take:
    """voice.py backend: create(text) returns the clip of that line, cut from one take of the whole script"""
    def __init__(self, E, out):
        self.E, self.out, self.clips = E, out, None

    def _make(self):
        import align, numpy as np, soundfile as sf
        lines = segments(self.E)
        spoken = segments_tts(self.E)   # tags are performed, not spoken; alignment below uses the plain lines
        full = f"{self.out}/gemini_{hashlib.md5((tag(self.E) + '|' + chr(10).join(spoken) + '|' + '|'.join(map(str, segments_style(self.E)))).encode()).hexdigest()[:10]}.wav"
        styles = segments_style(self.E)
        if not os.path.exists(full): synth(list(zip(spoken, styles)) if any(styles) else chr(10).join(spoken), self.E.get('gemini_voice', 'Charon'), full, self.E.get('gemini_style', STYLE))
        s, sr = sf.read(full, dtype='float32'); s = s if s.ndim == 1 else s.mean(1)
        W = align.words(full, ' '.join(lines))                  # same tokenisation as align.words → split by token count
        n = [len([t for t in ln.replace('...', '… ').replace('…', '… ').split() if align.norm(t)]) for ln in lines]
        spans, i = [], 0
        for c in n: spans.append((W[i]['t0'], W[i + c - 1]['t1'])); i += c
        talk = sum(b - a for a, b in spans)
        tempo = min(1.3, max(1.0, float(self.E.get('gemini_wpm', 185)) / (sum(n) / talk * 60)))
        print(f'gemini take: {len(s) / sr:.1f}s, {sum(n) / talk * 60:.0f} wpm → tempo {tempo:.2f}', flush=True)
        self.clips = {}
        for j, (ln, (a, b)) in enumerate(zip(lines, spans)):
            lo = 0 if j == 0 else (spans[j - 1][1] + a) / 2
            hi = len(s) / sr if j == len(lines) - 1 else (b + spans[j + 1][0]) / 2
            clip = s[int(lo * sr): int(hi * sr)]
            if tempo > 1.001:
                pcm = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', '-', '-filter:a', f'atempo={tempo:.3f}',
                                      '-f', 'f32le', '-'], input=clip.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
                clip = np.frombuffer(pcm, np.float32)
            self.clips[ln] = (clip, sr)

    def create(self, text, **kw):
        if self.clips is None: self._make()
        if text not in self.clips: import numpy as np; return np.zeros(2400, np.float32), 24000   # unused default outro
        return self.clips[text]


def script(ep, lang):
    E = json.load(open(f'episodes/{ep}.json'))
    segs = list(E.get('vo_open', [])) + [v for sc in E['scenes'] for v in sc.get('vo', [])]
    return ' '.join(s['text'] if lang == 'en' else s.get(lang, '') for s in segs).strip()


if __name__ == '__main__':
    if not os.environ.get('GEMINI_API_KEY'): sys.exit('secret GEMINI_API_KEY missing (GitHub → Settings → Secrets → Actions)')
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == 'audition':                                # gemini_tts.py audition <ep> Voice[:style-key] …  → first ~45 s of the episode in each voice
        ep, picks = args[0], args[1:]
        E = json.load(open(f'episodes/{ep}.json')); segs = [v for sc in E['scenes'] for v in sc.get('vo', [])][:4]
        text = ' '.join(v['text'] for v in segs)
        STY = {'natural': 'A real person telling a friend a gripping true story, recorded close to the mic. Conversational and warm, natural pace changes, small breaths, emphasis on surprising words; never an announcer.',
               'doc': 'Calm documentary narrator, warm and curious, unhurried.'}
        for p in picks:
            v, _, k = p.partition(':'); synth(text, v, f'{OUT}/samples/{ep}_{v}_{k or "natural"}.wav', STY[k or 'natural']); print('audition', v, k or 'natural', flush=True)
        sys.exit(0)
    if cmd == 'samples':
        en, de = script('186', 'en'), script('186', 'de')
        for v in args or ['Charon', 'Sadaltager', 'Iapetus', 'Algieba', 'Gacrux', 'Puck']:
            synth(en, v, f'{OUT}/samples/{v}_en.wav'); print('sample', v, 'en', flush=True)
        for v in (args or ['Charon', 'Sadaltager'])[:2]:
            synth(de, v, f'{OUT}/samples/{v}_de.wav'); print('sample', v, 'de', flush=True)

#!/usr/bin/env python3
"""Series autopilot (owner 17.12.2026: the story channel must run every day without his PC).
One compact spec series/<slug>/<ep>.json (written by the daily cloud routine, see docs/series-autopilot.md) →
episodes/<ep>.json (comic engine, scripts/comic/series.js), uploads/<ep>.md and scripts/comic/ep<ep>/clips.json
(start frames drawn AND animated on Kaggle by scripts/animate/kernel.py: SDXL-Lightning + Wan 2.2).

    python3 scripts/series_ep.py series/<slug>/<ep>.json        # checks the spec, writes the three files
"""
import json, os, re, sys

IDENTITY = ('Faces, hair, clothes and bodies keep exactly the same look and identity as in the first frame; '
            'no head turning away, no new faces, the character stays in frame.')
LANGS = ('de', 'es', 'fr')
NUMBER_WORDS = set('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million first second third'.split())


def words(text): return re.findall(r"[a-z0-9']+", text.lower())


def check(S):
    for k in ('ep', 'series', 'slug', 'part', 'parts', 'title', 'q', 'pin', 'desc', 'style', 'music', 'open', 'scenes', 'events', 'shots', 'until', 'end'):
        assert k in S, f'spec misses "{k}"'
    segs = [S['open']] + S['scenes']
    for s in segs:
        for k in ('text', 'cap') + LANGS: assert s.get(k), f'segment "{s.get("text", "?")[:30]}" misses {k}'
    assert 3 <= len(S['scenes']) <= 5, 'want 3-5 scenes (≈4 beats, ≤ 25 s)'
    assert 3 <= len(S['shots']) <= 5, 'want 3-4 shots, at most 5 (Kaggle GPU time: 3 episodes a day must fit one run and the free weekly quota)'
    n = sum(len(words(s['text'])) for s in segs)
    assert n <= 75, f'{n} words: too long for ≤ 25 s'
    for name, (i, w) in S['events'].items():
        assert 0 <= i < len(segs), f'event {name}: segment {i} does not exist'
        assert w in words(segs[i]['text']), f'event {name}: "{w}" is not spoken in segment {i}'
        assert w not in NUMBER_WORDS, f'event {name}: "{w}" is a number word; Whisper writes digits ("11"), pick another word'
    ev = set(S['events'])
    def tref(x):
        if isinstance(x, (int, float)) or x == 'end': return
        m = re.match(r'^([a-z0-9_]+)([+-][\d.]+)?$', x, re.I); assert m and m.group(1) in ev, f'unknown time "{x}" (add it to events)'
    for sh in S['shots']:
        for k in ('name', 'from', 'to', 'draw'): assert k in sh, f'shot misses {k}'
        assert re.fullmatch(r'[a-z0-9_]+', sh['name']), f'shot name {sh["name"]}: lowercase letters/digits only'
        assert sh.get('still') or sh.get('move'), f'shot {sh["name"]}: needs "move" (what moves) or "still": true'
        tref(sh['from']); tref(sh['to'])
    for k in (S['until'], S['end']): tref(k)
    assert len({sh['name'] for sh in S['shots']}) == len(S['shots']), 'shot names must be unique'
    assert 'Krux' not in S['music'], 'no Rafael Krux (Content ID claims)'


def expand(S, p):
    for k, v in S.get('chars', {}).items(): p = p.replace('{' + k + '}', v)
    assert '{' not in p, f'unknown character placeholder in: {p[:80]}'
    return p


def build(S):
    ep, d = S['ep'], f"scripts/comic/ep{S['ep']}"
    seg = lambda s: dict(at=0.15, **{k: v for k, v in s.items() if k not in ('beat',)})
    scenes = [seg(s) for s in S['scenes']]; scenes[-1]['cta'] = True
    fin = S['part'] == S['parts']
    E = {'ep': ep, 'title': f"{S['series']} · Part {S['part']}", 'format': 'mini-series', 'series': S['series'], 'channel': 'ome',
         'engine': 'hyperframes', 'oneAsk': True, 'voice': 'gemini', 'gemini_voice': S.get('voice', 'Fenrir'), 'gemini_wpm': S.get('wpm', 110),
         'speed': 1.0, 'mood': 'calm', 'prog': 0, 'langs': ['en', 'de', 'es', 'fr'], 'gemini_style': S.get('voice_style', 'telling a story fast and close to the mic, tense and real'),
         'hook': [], 'cta': {'q': S['q']}, 'vo_open': [seg(S['open'])],
         'scenes': [{'dur': 1.0, 'beat': s.get('beat', f'b{i}'), 'vo': [scenes[i]], 'hf': {'tpl': 'plain', 'name': s.get('beat', f'b{i}')}} for i, s in enumerate(S['scenes'])],
         'photos': [{'id': 'music', 'audio': S['music'], 'from': S.get('music_from', 0), 'len': 60, 'gain': S.get('music_gain', 1.0)}],
         'hf': {'style': 'doku', 'custom': 'hf_real'}, 'hf_open': {'tpl': 'plain', 'name': 'hook'}}
    sp = {k: v for s in [S['open']] + S['scenes'] for k, v in s.get('spell', {}).items()}
    if sp: E['spell'] = sp
    shots = []
    for sh in S['shots']:
        o = {'from': sh['from'], 'to': sh['to'], 'zoom': sh.get('zoom', [1.0, 1.12]), 'focus': sh.get('focus', [[.5, .45], [.5, .45]]), 'fx': sh.get('fx', {})}
        if sh.get('still'): o['img'] = sh['name'] + '.jpg'
        else: o.update(vid=f"clips/{sh['name']}.webm", rate=sh.get('rate', .5))
        shots.append(o)
    E['comic'] = {'dir': d, 'tag': f"{S['series']} · {'FINALE' if fin else 'PART %d' % S['part']}", 'title_until': S['until'], 'look': 'raw',
                  'next': 'THE END?' if fin else 'PART %d' % (S['part'] + 1), 'next_at': S['end'], 'events': S['events'], 'shots': shots, 'cues': S.get('cues', [])}
    clips = [{'name': sh['name'], 'image_prompt': S['style'] + ', ' + expand(S, sh['draw']) + ', vertical composition, no text',
              'prompts': [S['style'] + '. ' + expand(S, sh.get('move', 'almost still, slow breathing')) + ' ' + IDENTITY], 'frames': 61,
              **({'still': True} if sh.get('still') else {})} for sh in S['shots']]
    os.makedirs(d, exist_ok=True)
    json.dump({'clips': clips}, open(f'{d}/clips.json', 'w'), indent=1, ensure_ascii=False)
    open(f'episodes/{ep}.json', 'w').write(json.dumps(E, indent=1, ensure_ascii=False) + '\n')
    nxt = 'so you don’t miss the next story' if fin else f"for part {S['part'] + 1}"
    md = f"""# #{ep} {S['series']} · Part {S['part']}{' (finale)' if fin else ''} (animated mini-series, fiction)

**Title:** {S['title']}
**Alt title:** {S.get('alt', S['title'])}

**Description:**
{S['desc']}

{S['series']} is an original animated mini-series on One More Episode. New part every day. {S['q']} Tell us 👇 and follow {nxt}.

Fiction. Characters and story are made up. Illustrations and animation generated with open AI models (SDXL-Lightning, Wan 2.2); voice: AI narrator.
Music: {S.get('music_credit', S['music'].replace('File:', ''))}, via Wikimedia Commons.

{S.get('tags', '#shorts #story #animation #miniseries')}

**Pinned comment:** {S['pin']}

**Audio tracks:** wiki_roulette_{ep}_de.m4a (German), wiki_roulette_{ep}_es.m4a (Spanish), wiki_roulette_{ep}_fr.m4a (French)

**Settings:** Channel One More Episode · Playlist "{S['series']}" · Made for kids: No · Altered or synthetic content: Yes (AI-generated illustrations and animation) · Category: Film & Animation · format: mini-series · engine: comic (series autopilot, workflow series-episode.yml)

## Deutsch
**Titel:** {S['title_de']}

## Español
**Título:** {S['title_es']}

## Français
**Titre :** {S['title_fr']}
"""
    open(f'uploads/{ep}.md', 'w').write(md)


if __name__ == '__main__':
    S = json.load(open(sys.argv[1]))
    for k in ('title_de', 'title_es', 'title_fr'): assert S.get(k), f'spec misses "{k}"'
    check(S); build(S); print(S['ep'], 'ok:', f"episodes/{S['ep']}.json uploads/{S['ep']}.md scripts/comic/ep{S['ep']}/clips.json")

#!/usr/bin/env python3
"""LAST STOP parts 2–5 (#235–#238), original animated mini-series (fiction), written as one season (owner 03.12.2026: produce ahead).
Serial craft (story-skills:genre-craft): each part answers the last cliffhanger at once, reveals one thing, escalates, ends on a new question.
Season rules: whoever gets off at the station becomes the station (faces in the tiles); the old woman wants someone to take Leo's place.
Writes episodes/<ep>.json and uploads/<ep>.md. Part 1 is scripts/mk234.py."""
import json
def seg(text, cap, de, es, fr, **kw): return dict(at=0.15, text=text, cap=cap, de=de, es=es, fr=fr, **kw)
MUSIC = 'File:Rafael Krux - Lights - Creepy Ambient Suspense (cc-by) (filmmusic).mp3'
P = {}

P[235] = dict(part=2, q='Should Leo trust Sam?', title='It wasn’t my mom. Her smile kept stretching \U0001f687 (Part 2)', alt='LAST STOP · Part 2: Every tile was a face #shorts',
 de='Das war nicht meine Mutter. Ihr Lächeln wurde immer breiter \U0001f687 (Teil 2)', es='No era mi madre. Su sonrisa no paraba de estirarse \U0001f687 (Parte 2)', fr='Ce n’était pas ma mère. Son sourire n’arrêtait pas de s’étirer \U0001f687 (Partie 2)',
 desc='It wasn’t Leo’s mom. The old woman pulls him back, and as the train leaves he sees the walls: every tile is a face. The next stop has his best friend’s name, and Sam is holding a sign.',
 pin='Would you trust Sam or the old woman? \U0001f440 Part 3 tomorrow.', until='stretching', end='woman+0.8',
 open=seg("It wasn't my mom. Her smile kept stretching.", "It *wasn't* my mom. Her smile kept *stretching.*", 'Das war nicht meine Mutter. Ihr Lächeln wurde immer breiter.', 'No era mi madre. Su sonrisa no paraba de estirarse.', 'Ce n’était pas ma mère. Son sourire n’arrêtait pas de s’étirer.', tts="It wasn't my mom. <short pause> Her smile kept... stretching.", style='horrified, fast, low'),
 scenes=[('grab', seg("The old woman yanked me back. The doors slammed shut.", "The old woman *yanked* me back. The doors *slammed* shut.", 'Die alte Frau riss mich zurück. Die Türen knallten zu.', 'La anciana tiró de mí. Las puertas se cerraron de golpe.', 'La vieille dame m’a tiré en arrière. Les portes ont claqué.', style='fast, breathless')),
   ('tiles', seg("As we pulled away, I saw the walls. Every tile was a face.", "As we pulled away, I saw the walls. Every tile was a *face.*", 'Als wir losfuhren, sah ich die Wände. Jede Kachel war ein Gesicht.', 'Al arrancar, vi las paredes. Cada azulejo era una cara.', 'Quand on est repartis, j’ai vu les murs. Chaque carreau était un visage.', tts="As we pulled away, I saw the walls. <short pause> Every tile... was a face.", style='slow, horrified whisper')),
   ('next', seg("Then the speaker crackled. Next stop: Sam Ortiz. My best friend.", "Then the speaker crackled. Next stop: *Sam Ortiz.* My *best friend.*", 'Dann knackte der Lautsprecher. Nächste Station: Sam Ortiz. Mein bester Freund.', 'Entonces crujió el altavoz. Próxima parada: Sam Ortiz. Mi mejor amigo.', 'Puis le haut-parleur a grésillé. Prochain arrêt : Sam Ortiz. Mon meilleur ami.', style='tense, disbelief')),
   ('sign', seg("Sam was on the platform, holding a sign. Don't trust the old woman.", "Sam was on the platform, holding a sign. *Don't trust the old woman.*", 'Sam stand auf dem Bahnsteig und hielt ein Schild hoch. Trau der alten Frau nicht.', 'Sam estaba en el andén con un cartel. No confíes en la anciana.', 'Sam était sur le quai, avec une pancarte. Ne fais pas confiance à la vieille dame.', tts="Sam was on the platform, holding a sign. <short pause> Don't trust the old woman.", style='whisper, chilled', cta=True))],
 events={'smile': [0, 'smile'], 'stretching': [0, 'stretching'], 'yanked': [1, 'yanked'], 'slammed': [1, 'slammed'], 'walls': [2, 'walls'], 'face': [2, 'face'], 'speaker': [3, 'speaker'], 'sam': [3, 'sam'], 'friend': [3, 'friend'], 'sign': [4, 'sign'], 'trust': [4, 'trust'], 'woman': [4, 'woman']},
 shots=[{'from': 0, 'to': 'yanked-0.2', 'img': 'smile.jpg', 'zoom': [1.0, 1.25], 'focus': [[.45, .35], [.45, .38]], 'fx': {'sting': 'stretching', 'flicker': True}},
   {'from': 'yanked-0.2', 'to': 'walls-0.3', 'img': 'grab.jpg', 'zoom': [1.0, 1.12], 'focus': [[.5, .45], [.5, .45]], 'fx': {}},
   {'from': 'walls-0.3', 'to': 'speaker-0.2', 'img': 'tiles.jpg', 'zoom': [1.0, 1.2], 'focus': [[.5, .5], [.5, .5]], 'fx': {'sting': 'face'}},
   {'from': 'speaker-0.2', 'to': 'end', 'vid': 'clips/sam.webm', 'rate': .5, 'zoom': [1.0, 1.14], 'focus': [[.5, .45], [.5, .42]], 'fx': {'sign': {'at': 'sam', 'txt': 'SAM ORTIZ', 'sub': 'NEXT STOP', 'y': 600}, 'note': {'at': 'trust', 'lines': ['DON’T TRUST', 'THE OLD', 'WOMAN']}, 'flicker': True}}],
 cues=[['stretching', 0, 'hit', .7], ['yanked', 0, 'whoosh', .6], ['slammed', 0, 'thump', .9], ['face', 0, 'hit', .7], ['speaker', 0, 'glitch', .5], ['trust', 0, 'hit', .9]])

P[236] = dict(part=3, q='Who is driving the train?', title='I turned around. The old woman was gone \U0001f687 (Part 3)', alt='LAST STOP · Part 3: Nobody is driving #shorts',
 de='Ich drehte mich um. Die alte Frau war weg \U0001f687 (Teil 3)', es='Me di la vuelta. La anciana ya no estaba \U0001f687 (Parte 3)', fr='Je me suis retourné. La vieille dame avait disparu \U0001f687 (Partie 3)',
 desc='Leo turns around: the old woman is gone, only her ticket from 1964 is left. Then every passenger stands up and walks toward him. He runs to the front of the train, and the driver’s cabin is empty.',
 pin='Who is driving the train? \U0001f440 Part 4 tomorrow.', until='gone', end='driving+1.0',
 open=seg("I turned around. The old woman was gone.", "I turned around. The old woman was *gone.*", 'Ich drehte mich um. Die alte Frau war weg.', 'Me di la vuelta. La anciana ya no estaba.', 'Je me suis retourné. La vieille dame avait disparu.', tts="I turned around... <short pause> the old woman was gone.", style='tense, fast'),
 scenes=[('ticket', seg("Only her ticket was left. One way. Nineteen sixty-four.", "Only her ticket was left. *One way.* *1964.*", 'Nur ihr Ticket lag noch da. Nur Hinfahrt. 1964.', 'Solo quedaba su billete. Solo ida. 1964.', 'Il ne restait que son ticket. Aller simple. 1964.', spell={'Nineteen sixty-four': '1964'}, style='quiet disbelief')),
   ('crowd', seg("Then every passenger stood up. And walked toward me.", "Then *every* passenger stood up. And walked toward *me.*", 'Dann standen alle Fahrgäste auf. Und kamen auf mich zu.', 'Entonces todos los pasajeros se levantaron. Y caminaron hacia mí.', 'Puis tous les passagers se sont levés. Et ont marché vers moi.', tts="Then every passenger stood up. <breath> And walked toward me.", style='rising panic')),
   ('run', seg("I ran to the front of the train.", "I *ran* to the front of the train.", 'Ich rannte nach vorne zum Fahrer.', 'Corrí hacia la parte delantera del tren.', 'J’ai couru vers l’avant du train.', tts="<heavy breath> I RAN to the front of the train.", style='running, out of breath')),
   ('cabin', seg("But the driver's cabin was empty. Nobody was driving.", "But the driver's cabin was *empty.* *Nobody* was driving.", 'Aber die Fahrerkabine war leer. Niemand fuhr den Zug.', 'Pero la cabina del conductor estaba vacía. Nadie conducía.', 'Mais la cabine du conducteur était vide. Personne ne conduisait.', tts="But the driver's cabin was empty. <short pause> Nobody... was driving.", style='horrified whisper', cta=True))],
 events={'turned': [0, 'turned'], 'gone': [0, 'gone'], 'ticket': [1, 'ticket'], 'oneway': [1, 'one'], 'stood': [2, 'stood'], 'walked': [2, 'walked'], 'ran': [3, 'ran'], 'empty': [4, 'empty'], 'nobody': [4, 'nobody'], 'driving': [4, 'driving']},
 shots=[{'from': 0, 'to': 'stood-0.2', 'vid': 'clips/seat.webm', 'zoom': [1.0, 1.15], 'focus': [[.45, .55], [.5, .62]], 'fx': {'sign': {'at': 'oneway', 'style': 'ticket', 'txt': 'ONE WAY', 'sub': 'ADMIT ONE', 'foot': '23 NOV 1964 · NO RETURN', 'y': 1050}}},
   {'from': 'stood-0.2', 'to': 'ran-0.2', 'vid': 'clips/crowd.webm', 'zoom': [1.0, 1.12], 'focus': [[.5, .45], [.5, .45]], 'fx': {'flicker': True, 'heartbeat': True}},
   {'from': 'ran-0.2', 'to': 'empty-0.3', 'vid': 'clips/run.webm', 'rate': .45, 'zoom': [1.0, 1.06], 'focus': [[.5, .5], [.5, .5]], 'fx': {'heartbeat': True}},
   {'from': 'empty-0.3', 'to': 'end', 'vid': 'clips/cabin.webm', 'zoom': [1.0, 1.12], 'focus': [[.5, .4], [.5, .38]], 'fx': {'sting': 'nobody'}}],
 cues=[['gone', 0, 'hit', .7], ['ticket', 0, 'paper', .5], ['stood', 0, 'riser', .45], ['ran', 0, 'whoosh', .6], ['nobody', 0, 'hit', .9]])

P[237] = dict(part=4, q='Would you give her your ticket?', title='To get off, give your ticket to someone who gets on \U0001f687 (Part 4)', alt='LAST STOP · Part 4: The deal #shorts',
 de='Um auszusteigen, gib dein Ticket jemandem, der einsteigt \U0001f687 (Teil 4)', es='Para bajar, da tu billete a alguien que suba \U0001f687 (Parte 4)', fr='Pour descendre, donne ton ticket à quelqu’un qui monte \U0001f687 (Partie 4)',
 desc='Nobody is driving, but there is a note on the dashboard: to get off, give your ticket to someone who gets on. At the next stop a little girl gets on alone, and someone is standing right behind her.',
 pin='Would you give her your ticket? \U0001f440 Final part tomorrow.', until='dashboard', end='her2+1.0',
 open=seg("Nobody was driving. Just a note on the dashboard.", "Nobody was driving. Just a *note* on the dashboard.", 'Niemand fuhr. Nur ein Zettel auf dem Armaturenbrett.', 'Nadie conducía. Solo una nota en el salpicadero.', 'Personne ne conduisait. Juste un mot sur le tableau de bord.', style='tense, quiet, fast'),
 scenes=[('note', seg("To get off, give your ticket to someone who gets on.", "To get off, give your *ticket* to someone who gets *on.*", 'Um auszusteigen, gib dein Ticket jemandem, der einsteigt.', 'Para bajar, da tu billete a alguien que suba.', 'Pour descendre, donne ton ticket à quelqu’un qui monte.', style='reading slowly, low')),
   ('girl', seg("At the next stop, a little girl got on. Alone.", "At the next stop, a little *girl* got on. *Alone.*", 'An der nächsten Station stieg ein kleines Mädchen ein. Allein.', 'En la siguiente parada subió una niña. Sola.', 'Au prochain arrêt, une petite fille est montée. Seule.', tts="At the next stop, a little girl got on. <short pause> Alone.", style='soft, worried')),
   ('hold', seg("I held out my ticket. My hand was shaking.", "I held out my *ticket.* My hand was *shaking.*", 'Ich hielt ihr mein Ticket hin. Meine Hand zitterte.', 'Le tendí mi billete. Me temblaba la mano.', 'J’ai tendu mon ticket. Ma main tremblait.', tts="I held out my ticket. <breath> My hand was shaking.", style='guilty, trembling')),
   ('behind', seg("Then I saw who was standing behind her.", "Then I saw who was standing *behind her.*", 'Dann sah ich, wer hinter ihr stand.', 'Entonces vi quién estaba detrás de ella.', 'Puis j’ai vu qui se tenait derrière elle.', tts="Then I saw who was standing... behind her.", style='slow horrified whisper', cta=True))],
 events={'note': [0, 'note'], 'dashboard': [0, 'dashboard'], 'off': [1, 'off'], 'ticket': [1, 'ticket'], 'on': [1, 'on'], 'girl': [2, 'girl'], 'alone': [2, 'alone'], 'held': [3, 'held'], 'shaking': [3, 'shaking'], 'saw': [4, 'saw'], 'her2': [4, 'her']},
 shots=[{'from': 0, 'to': 'girl-0.2', 'vid': 'clips/cabin.webm', 'zoom': [1.15, 1.35], 'focus': [[.5, .55], [.5, .58]], 'fx': {'note': {'at': 'note', 'lines': ['To get off,', 'give your ticket', 'to someone', 'who gets on.']}}},
   {'from': 'girl-0.2', 'to': 'saw-0.2', 'vid': 'clips/girl.webm', 'zoom': [1.0, 1.1], 'focus': [[.45, .45], [.45, .42]], 'fx': {'sign': {'at': 'held', 'style': 'ticket', 'txt': 'ONE WAY', 'sub': 'ADMIT ONE · LEO MARTIN', 'foot': 'TONIGHT · NO RETURN', 'y': 1300}, 'heartbeat': True}},
   {'from': 'saw-0.2', 'to': 'end', 'vid': 'clips/girlold.webm', 'zoom': [1.0, 1.15], 'focus': [[.6, .3], [.62, .26]], 'fx': {'sting': 'her2', 'flicker': True}}],
 cues=[['note', 0, 'paper', .5], ['girl', 0, 'ding', .4], ['held', 0, 'riser', .4], ['her2', 0, 'hit', .9]])

P[238] = dict(part=5, q='Season 2?', title='I tore my ticket in half. Then everything went black \U0001f687 (Part 5, Finale)', alt='LAST STOP · Finale: Return ticket #shorts',
 de='Ich zerriss mein Ticket. Dann wurde alles schwarz \U0001f687 (Teil 5, Finale)', es='Rompí mi billete. Entonces todo se volvió negro \U0001f687 (Parte 5, Final)', fr='J’ai déchiré mon ticket. Puis tout est devenu noir \U0001f687 (Partie 5, Finale)',
 desc='The old woman wants Leo to give the girl his ticket. Then he understands: everyone who gave their ticket away got off, into the walls. He tears his ticket in half, wakes up at sunrise with the girl safe, and finds a new ticket in his pocket.',
 pin='Would you ride it again? \U0001f687\U0001f440 Season 2?', until='whispered', end='night+0.9',
 open=seg("It was the old woman. Go on, she whispered. Give it to her.", "It was the *old woman.* Go on, she whispered. *Give it to her.*", 'Es war die alte Frau. Los, flüsterte sie. Gib es ihr.', 'Era la anciana. Vamos, susurró. Dáselo.', 'C’était la vieille dame. Vas-y, a-t-elle chuchoté. Donne-le-lui.', tts="It was the old woman. <short pause> Go on, she whispered... give it to her.", style='fast, then a raspy sweet whisper'),
 scenes=[('walls', seg("Then I got it. Everyone who gave their ticket away got off. Into the walls.", "Then I got it. Everyone who gave their ticket away got off. *Into the walls.*", 'Dann verstand ich es. Jeder, der sein Ticket weggab, stieg aus. In die Wände.', 'Entonces lo entendí. Todos los que dieron su billete bajaron. A las paredes.', 'Alors j’ai compris. Tous ceux qui avaient donné leur ticket sont descendus. Dans les murs.', tts="Then I got it. Everyone who gave their ticket away got off... <short pause> into the walls.", style='realization, horrified')),
   ('tear', seg("So I tore my ticket in half. And everything went black.", "So I *tore* my ticket in half. And everything went *black.*", 'Also zerriss ich mein Ticket. Und alles wurde schwarz.', 'Así que rompí mi billete. Y todo se volvió negro.', 'Alors j’ai déchiré mon ticket. Et tout est devenu noir.', tts="So I TORE my ticket in half. <short pause> And everything went black.", style='fierce, then sudden quiet')),
   ('dawn', seg("I woke up at sunrise. The girl was safe, holding my hand.", "I woke up at *sunrise.* The girl was *safe,* holding my hand.", 'Ich wachte bei Sonnenaufgang auf. Das Mädchen war in Sicherheit und hielt meine Hand.', 'Desperté al amanecer. La niña estaba a salvo, cogida de mi mano.', 'Je me suis réveillé au lever du soleil. La petite était saine et sauve, sa main dans la mienne.', tts="<sigh> I woke up at sunrise. The girl was safe... holding my hand.", style='calm, exhausted, relieved')),
   ('pocket', seg("Then I found a new ticket in my pocket. Return. Tomorrow night.", "Then I found a new ticket in my pocket. *Return.* *Tomorrow night.*", 'Dann fand ich ein neues Ticket in meiner Tasche. Rückfahrt. Morgen Nacht.', 'Entonces encontré un billete nuevo en el bolsillo. Vuelta. Mañana por la noche.', 'Puis j’ai trouvé un nouveau ticket dans ma poche. Retour. Demain soir.', tts="Then I found a new ticket in my pocket. <short pause> Return... tomorrow night.", style='slow, chilling whisper', cta=True))],
 events={'woman': [0, 'woman'], 'whispered': [0, 'whispered'], 'give': [0, 'give'], 'got': [1, 'got'], 'walls': [1, 'walls'], 'tore': [2, 'tore'], 'black': [2, 'black'], 'sunrise': [3, 'sunrise'], 'safe': [3, 'safe'], 'new': [4, 'new'], 'ret': [4, 'return'], 'night': [4, 'night']},
 shots=[{'from': 0, 'to': 'got-0.2', 'vid': 'clips/girlold.webm', 'rate': .5, 'zoom': [1.1, 1.3], 'focus': [[.62, .28], [.62, .26]], 'fx': {'flicker': True}},
   {'from': 'got-0.2', 'to': 'tore-0.2', 'img': 'tiles.jpg', 'zoom': [1.0, 1.25], 'focus': [[.4, .4], [.45, .45]], 'fx': {'sting': 'walls'}},
   {'from': 'tore-0.2', 'to': 'black+0.15', 'vid': 'clips/tear.webm', 'rate': .6, 'zoom': [1.0, 1.08], 'focus': [[.5, .5], [.5, .5]], 'fx': {'glitch': 'tore', 'sting': 'black'}},
   {'from': 'black+0.15', 'to': 'new-0.2', 'vid': 'clips/dawn.webm', 'zoom': [1.0, 1.08], 'focus': [[.45, .5], [.45, .5]], 'fx': {}},
   {'from': 'new-0.2', 'to': 'end', 'vid': 'clips/pocket.webm', 'zoom': [1.0, 1.12], 'focus': [[.4, .55], [.4, .55]], 'fx': {'sign': {'at': 'ret', 'style': 'ticket', 'txt': 'RETURN', 'sub': 'ADMIT ONE · LEO MARTIN', 'foot': 'TOMORROW NIGHT', 'y': 1250}, 'sting': 'night'}}],
 cues=[['whispered', 0, 'riser', .4], ['walls', 0, 'hit', .8], ['tore', 0, 'crack', .9], ['black', 0, 'boom', 1.0], ['sunrise', 0, 'ding', .3], ['ret', 0, 'stamp', .7], ['night', 0, 'hit', .9]], next='THE END?', next2='')

MD = """# #{ep} LAST STOP · Part {part}{fin} (animated mini-series, fiction)

**Title:** {title}
**Alt title:** {alt}

**Description:**
{desc}

LAST STOP is an original animated mini-series. New part every day. {q} Tell us \U0001f447 and follow{follow}.

Fiction. Characters and story are made up. Illustrations generated with AI (Figma) and animated by us; voice: AI narrator.
Music: "Lights - Creepy Ambient Suspense" by Rafael Krux, CC BY 4.0, via Wikimedia Commons.

#shorts #story #horror #animation #scary

**Pinned comment:** {pin}

**Audio tracks:** wiki_roulette_{ep}_de.m4a (German), wiki_roulette_{ep}_es.m4a (Spanish), wiki_roulette_{ep}_fr.m4a (French)

**Settings:** Playlist "LAST STOP" · Made for kids: No · Altered or synthetic content: Yes (AI-generated illustrations) · Category: Film & Animation · format: mini-series · engine: comic (scripts/comic/series.js, workflow offline-render.yml world=comic) · Best upload time for US viewers: 9–11 pm German time

## Deutsch
**Titel:** {de}

## Español
**Título:** {es}

## Français
**Titre :** {fr}
"""

for ep, d in P.items():
    E = {'ep': ep, 'title': f"LAST STOP · Part {d['part']}", 'format': 'mini-series', 'series': 'LAST STOP',
         'engine': 'hyperframes', 'oneAsk': True, 'voice': 'gemini', 'gemini_voice': 'Fenrir', 'gemini_wpm': 100, 'speed': 1.0, 'mood': 'calm', 'prog': 0, 'langs': ['en', 'de', 'es', 'fr'],
         'gemini_style': 'scared teenage boy telling it fast, close to the mic, tense and real', 'hook': [], 'cta': {'q': d['q']},
         'vo_open': [d['open']], 'scenes': [{'dur': 1.0, 'beat': b, 'vo': [s], 'hf': {'tpl': 'plain', 'name': b}} for b, s in d['scenes']],
         'photos': [{'id': 'music', 'audio': MUSIC, 'from': 20 + 20 * d['part'], 'len': 60, 'gain': .9}],
         'hf': {'style': 'doku', 'custom': 'hf_real'}, 'hf_open': {'tpl': 'plain', 'name': 'hook'}}
    sp = {k: v for _, s in d['scenes'] for k, v in s.pop('spell', {}).items()}
    if sp: E['spell'] = sp
    E['comic'] = {'dir': f'scripts/comic/ep{ep}', 'tag': f"LAST STOP · {'FINALE' if d['part'] == 5 else 'PART %d' % d['part']}", 'title_until': d['until'], 'look': 'raw',
                  'next': d.get('next', 'PART %d' % (d['part'] + 1)), 'next_at': d['end'], 'events': d['events'], 'shots': d['shots'], 'cues': d['cues']}
    if 'next2' in d: E['comic']['next2'] = d['next2']
    open(f'episodes/{ep}.json', 'w').write(json.dumps(E, indent=1, ensure_ascii=False) + '\n')
    open(f'uploads/{ep}.md', 'w').write(MD.format(ep=ep, part=d['part'], fin=' (finale)' if d['part'] == 5 else '', follow=' for part %d' % (d['part'] + 1) if d['part'] < 5 else ' so you don’t miss season 2', **{k: d[k] for k in ('title', 'alt', 'desc', 'q', 'pin', 'de', 'es', 'fr')}))
    print(ep, 'ok')

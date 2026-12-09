"""Shot list and events for #242 The Bangladesh Bank heist (scripts/mk242.py imports this). 'vid' = animated Kaggle clip (clips/<name>.webm);
mk242 drops 'vid' when the clip isn't there yet (local previews), the still with the same name is used instead."""
Y = '#ffc857'
EV = {'feb': ('hook', 'february'), 'orders35': ('hook', 'thirtyfive'), 'never': ('hook', 'never'), 'street': ('hook', 'street'), 'strangest': ('hook', 'strangest'), 'printer0': ('hook', 'printer'),
      'year': ('email', 'year'), 'rasel': ('email', 'rasel'), 'exist': ('email', 'exist'), 'clicked': ('email', 'clicked'),
      'inside': ('inside', 'inside'), 'swift': ('inside', 'swift'), 'small': ('inside', 'small'), 'silent': ('inside', 'silent'),
      'waited': ('timing', 'waited'), 'struck': ('timing', 'struck'), 'weekend': ('timing', 'weekend'), 'newyork': ('timing', 'york'), 'lunar': ('timing', 'lunar'), 'phone': ('timing', 'phone'),
      'four': ('orders', 'four'), 'five': ('orders', 'five'), 'manila': ('orders', 'manila'), 'jupiter0': ('orders', 'jupiter'), 'srilanka': ('orders', 'lanka'),
      'noidea': ('printer', 'idea'), 'friday': ('printer', 'friday'), 'assumed': ('printer', 'assumed'), 'saturday': ('printer', 'saturday'), 'missing': ('printer', 'missing'), 'nobody': ('printer', 'nobody'),
      'why': ('jupiter', 'why'), 'remember': ('jupiter', 'remember'), 'reuters': ('jupiter', 'reuters'), 'tanker': ('jupiter', 'tanker'), 'held': ('jupiter', 'held'), 'fluke': ('jupiter', 'fluke'),
      'twenty': ('typo', 'twenty'), 'foundation': ('typo', 'foundation'), 'fandation': ('typo', 'fandation'), 'deutsche': ('typo', 'deutsche'), 'back': ('typo', 'back'),
      'gone': ('casinos', 'gone'), 'pesos': ('casinos', 'pesos'), 'exempt': ('casinos', 'exempt'), 'kim': ('casinos', 'kim'), 'recovered': ('casinos', 'recovered'), 'stillmissing': ('casinos', 'missing'),
      'who': ('who', 'who'), 'sony': ('who', 'sony'), 'lazarus': ('who', 'lazarus'), 'park': ('who', 'park'), 'bluntly': ('who', 'bluntly'), 'robbing': ('who', 'robbing'),
      'fallout': ('fallout', 'fallout'), 'resigned': ('fallout', 'resigned'), 'pesofine': ('fallout', 'billion'), 'convicted': ('fallout', 'convicted'), 'swiftsec': ('fallout', 'swift'),
      'biggest': ('end', 'biggest'), 'luck': ('end', 'luck'), 'comments': ('end', 'comments')}
def sh(frm, img, zoom=(1.0, 1.08), focus=((.5, .5), (.5, .5)), fx=(), vid=None, rate=.5):
    d = {'from': frm, 'img': img, 'zoom': list(zoom), 'focus': [list(focus[0]), list(focus[1])], 'fx': list(fx)}
    if vid: d.update(vid=f'clips/{vid}.webm', rate=rate, **({'vstart': 2.0} if vid == 'casino' else {}))   # casino clip flickers in its first 2 s
    return d
def src(at, t): return {'type': 'src', 'at': at, 'txt': t}
def lab(at, t, y=.12, until=None, c=Y):
    d = {'type': 'label', 'at': at, 'txt': t, 'x': .5, 'y': y, 'color': c}
    if until: d['until'] = until
    return d
SHOTS = [
 sh(0, 'vault.jpg', vid='vault', fx=[{'type': 'big', 'at': 'orders35-0.2', 'until': 'never-0.4', 'txt': '$951M', 'sub': '35 orders · February 2016', 'side': 'right'}]),
 sh('never-0.3', 'typo.jpg', vid='typo', rate=.2, fx=[lab('street', 'A STREET NAME · A SPELLING MISTAKE')]),
 sh('strangest-0.3', 'printer.jpg', vid='printer', rate=.35),
 sh('year-0.3', 'email.jpg', (1.0, 1.12), ((.5, .5), (.45, .5)), [{'type': 'title', 'at': 'year-0.2', 'until': 'rasel-0.5', 'kicker': 'WIKI ROULETTE', 'txt': 'The $1 billion bank heist'}, lab('rasel', '29 JAN 2015 · “RASEL AHLAM” · 16 EMPLOYEES', until='exist-0.3'), src('rasel', 'FBI complaint (via Daily Star); BBC')]),
 sh('exist-0.3', 'hacker.jpg', vid='hacker'),
 sh('small-0.3', 'printer.jpg', (1.12, 1.25), ((.65, .5), (.7, .5)), [lab('silent', 'THE PRINTER WOULD STAY SILENT')]),
 sh('waited-0.3', 'calendar.jpg', vid='calendar', fx=[lab('struck+0.5', 'THU 4 FEB 2016 · 20:36 DHAKA', until='weekend-0.3')]),
 sh('newyork-0.6', 'fedbank.jpg', vid='fedbank', fx=[lab('newyork', 'NEW YORK: A NORMAL THURSDAY MORNING')]),
 sh('lunar-0.6', 'calendar.jpg', (1.12, 1.25), ((.7, .4), (.75, .45)), [lab('lunar', 'MONDAY: LUNAR NEW YEAR · PHILIPPINES')]),
 sh('four-0.3', 'map.jpg', vid='map', fx=[{'type': 'bars', 'at': 'five-0.2', 'title': 'WHAT WENT THROUGH ($ MILLION)', 'max': 81, 'hi': 0, 'items': [['Manila, Jupiter Street', 81, '$81M'], ['Sri Lanka', 20, '$20M']]}, src('five', 'Reuters (2016); Wikipedia')]),
 sh('manila-0.3', 'branch.jpg', vid='branch', fx=[lab('jupiter0', 'JUPITER STREET · MANILA', until='srilanka-0.4')]),
 sh('noidea-0.3', 'printer.jpg', (1.1, 1.2), ((.6, .5), (.62, .5)), [lab('friday', 'FRI 08:45 · PRINTER NOT WORKING')]),
 sh('assumed-0.5', 'resign.jpg', (1.05, 1.15), ((.5, .5), (.5, .5)), [{'type': 'quote', 'at': 'assumed-0.3', 'txt': 'we assumed it was a common problem just like any other day', 'who': 'duty manager, Bangladesh Bank (Reuters)'}]),
 sh('saturday-0.3', 'morning.jpg', vid='morning', rate=.35, fx=[lab('missing-0.8', '“A FILE IS MISSING OR CHANGED”', until='nobody-1.5')]),
 sh('nobody-0.4', 'fedbank.jpg', (1.15, 1.3), ((.5, .5), (.5, .45))),
 sh('why-0.3', 'branch.jpg', (1.12, 1.25), ((.5, .5), (.55, .5)), [lab('remember+0.3', 'REMEMBER JUPITER STREET?', until='reuters-0.3')]),
 sh('reuters-0.3', 'capital.jpg', vid='capital', fx=[{'type': 'quote', 'at': 'tanker-1.0', 'until': 'held+0.4', 'txt': 'Jupiter was also the name of an oil tanker and a shipping company under United States’ sanctions against Iran.', 'who': 'Reuters (2016)'}, {'type': 'big', 'at': 'held+0.5', 'txt': '~$850M', 'sub': 'held by the Federal Reserve', 'side': 'right'}]),
 sh('twenty-0.3', 'typo.jpg', (1.15, 1.3), ((.4, .45), (.35, .45)), [{'type': 'big', 'at': 'fandation+0.2', 'txt': 'FANDATION', 'sub': 'instead of “Foundation”', 'size': 120}, lab('back', '$20 MILLION RECOVERED', y=.88), src('fandation', 'Reuters; Wikipedia')]),
 sh('gone-0.3', 'casino.jpg', vid='casino', rate=.4, fx=[lab('exempt+0.6', 'CASINOS: EXEMPT FROM MONEY-LAUNDERING RULES', until='kim-0.4')]),
 sh('kim-0.4', 'senate.jpg', (1.0, 1.1), ((.5, .5), (.5, .45)), [{'type': 'bars', 'at': 'recovered-0.4', 'title': 'THE $81 MILLION IN MANILA', 'max': 81, 'hi': 1, 'items': [['Recovered (about)', 15, '$15M'], ['Still missing (about)', 66, '$66M']]}, src('kim', 'Philippine Senate inquiry; Wikipedia')]),
 sh('who-0.3', 'wanted.jpg', (1.0, 1.12), ((.5, .45), (.5, .4)), [lab('lazarus', 'LAZARUS GROUP · LINKED TO NORTH KOREA', until='park-0.4')]),
 sh('park-0.4', 'hacker.jpg', (1.12, 1.25), ((.5, .4), (.5, .45)), [lab('park+0.6', 'SEPT 2018: U.S. CHARGES PARK JIN HYOK'), src('park', 'U.S. Department of Justice, 6 Sept 2018')]),
 sh('bluntly-0.3', 'capital.jpg', (1.12, 1.25), ((.5, .3), (.5, .35)), [{'type': 'quote', 'at': 'robbing-1.2', 'txt': 'that means that a nation state is robbing banks', 'who': 'Richard Ledgett, NSA deputy director'}]),
 sh('fallout-0.3', 'resign.jpg', (1.05, 1.18), ((.5, .5), (.5, .45)), [lab('resigned', 'GOVERNOR RESIGNED · 15 MARCH 2016')]),
 sh('pesofine-0.6', 'senate.jpg', (1.12, 1.25), ((.5, .5), (.55, .5)), [{'type': 'big', 'at': 'pesofine-0.2', 'until': 'convicted-0.4', 'txt': '₱1 billion', 'sub': 'fine for the Manila bank · the largest ever', 'side': 'right', 'size': 120}, lab('convicted', 'BRANCH MANAGER CONVICTED · 8 COUNTS', y=.88)]),
 sh('swiftsec-0.3', 'vault.jpg', (1.1, 1.2), ((.4, .5), (.45, .5))),
 sh('biggest-0.3', 'typo.jpg', (1.05, 1.15), ((.5, .5), (.5, .5))),
 sh('luck-0.6', 'printer.jpg', (1.0, 1.06), ((.5, .5), (.5, .5))),
]
END = [{'type': 'label', 'at': 'comments-0.6', 'txt': 'Could this still happen today? Yes or no \U0001f447', 'x': .5, 'y': .14, 'color': '#fff'}]
EV.update({'doesnt': ('inside', 'doesnt'), 'paper': ('inside', 'paper'), 'elegance': ('timing', 'elegance'), 'savings': ('orders', 'savings'), 'rejected': ('orders', 'rejected'),
           'clerk': ('typo', 'clerk'), 'letter': ('typo', 'letter'), 'named': ('casinos', 'named'), 'sixtyeight': ('casinos', 'sixtyeight'), 'resort': ('casinos', 'resort'),
           'wannacry': ('who', 'wannacry'), 'pages': ('who', 'pages'), 'appeal': ('fallout', 'appeal'), 'september': ('fallout', 'september'), 'congresswoman': ('fallout', 'congresswoman'),
           'think': ('end', 'think'), 'stranger': ('end', 'stranger')})
def _ins(after_from, *new):
    i = next(k for k, s in enumerate(SHOTS) if s['from'] == after_from); SHOTS[i + 1:i + 1] = list(new)
_ins('small-0.3', sh('doesnt-0.3', 'fedbank.jpg', (1.1, 1.22), ((.5, .45), (.5, .5)), [lab('doesnt+0.6', 'SWIFT SENDS MESSAGES — BANKS TRUST THEM')]), sh('paper-0.3', 'printer.jpg', (1.2, 1.35), ((.7, .55), (.72, .5))))
_ins('lunar-0.6', sh('elegance-0.6', 'vault.jpg', (1.12, 1.25), ((.5, .5), (.45, .5)), [{'type': 'quote', 'at': 'elegance-0.3', 'txt': 'So you see the elegance of the attack.', 'who': 'Rakesh Asthana, security expert (BBC)'}]))
_ins('elegance-0.6', sh('savings-0.3', 'fedbank.jpg', (1.0, 1.1), ((.5, .5), (.55, .5)), [lab('savings+0.3', "BANGLADESH'S RESERVES AT THE NEW YORK FED")]), sh('rejected-0.3', 'map.jpg', (1.12, 1.25), ((.5, .5), (.55, .5)), [lab('rejected', 'ALL 35 REJECTED — FIXED — SENT AGAIN')]))
_ins('twenty-0.3', sh('deutsche-0.6', 'fedbank.jpg', (1.15, 1.3), ((.4, .5), (.45, .5))), sh('clerk-0.6', 'senate.jpg', (1.12, 1.25), ((.3, .6), (.35, .6))), sh('letter-0.3', 'typo.jpg', (1.25, 1.4), ((.3, .45), (.28, .45)), [lab('letter+0.6', 'ONE WRONG LETTER = $20 MILLION SAVED', y=.88)]))
_ins('kim-0.4', sh('named-0.3', 'casino.jpg', (1.12, 1.25), ((.5, .5), (.55, .5))), sh('sixtyeight-0.6', 'branch.jpg', (1.12, 1.25), ((.5, .5), (.45, .5)), [lab('sixtyeight', 'THE MANILA BANK RETURNED $68,000 AT FIRST')]), sh('resort-0.8', 'casino.jpg', (1.2, 1.35), ((.4, .45), (.35, .5)), [lab('resort', '$29 MILLION THROUGH ONE CASINO RESORT')]))
_ins('park-0.4', sh('wannacry-0.6', 'hacker.jpg', (1.2, 1.35), ((.5, .35), (.5, .4)), [lab('wannacry', 'ALSO BLAMED FOR WANNACRY · MAY 2017')]), sh('pages-0.4', 'wanted.jpg', (1.12, 1.25), ((.45, .5), (.5, .5)), [lab('pages', '179-PAGE CRIMINAL COMPLAINT')]))
_ins('swiftsec-0.3', sh('appeal-1.5', 'resign.jpg', (1.12, 1.25), ((.6, .5), (.65, .55))), sh('september-0.3', 'senate.jpg', (1.12, 1.25), ((.5, .5), (.45, .5)), [lab('september+0.5', 'DHAKA COURT, SEPT 2025: RETURN ALL $81M')]), sh('congresswoman-0.3', 'fedbank.jpg', (1.12, 1.25), ((.5, .5), (.55, .45)), [{'type': 'quote', 'at': 'congresswoman+0.8', 'txt': 'one of the most terrifying that I’ve ever seen for financial markets', 'who': 'Rep. Carolyn Maloney'}]))
_ins('biggest-0.3', sh('think-0.3', 'hacker.jpg', (1.05, 1.15), ((.5, .5), (.5, .45))), sh('stranger-1.5', 'email.jpg', (1.1, 1.25), ((.5, .5), (.5, .45))))
EV.update({'teach': ('lessons', 'teach'), 'timing2': ('lessons', 'weapon'), 'third': ('lessons', 'third')})
SHOTS += [sh('teach-0.3', 'email.jpg', (1.12, 1.25), ((.5, .5), (.45, .5)), [lab('teach+1.0', '1 · ONE PERSON, ONE EMAIL')]), sh('timing2-0.6', 'calendar.jpg', (1.15, 1.3), ((.3, .5), (.25, .5)), [lab('timing2', '2 · TIMING IS A WEAPON')]), sh('third-0.3', 'typo.jpg', (1.2, 1.35), ((.35, .45), (.3, .45)), [lab('third', '3 · SOMEONE WHO LOOKS TWICE')])]

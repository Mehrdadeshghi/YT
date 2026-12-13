"""Shot list and events for #243 The men who vanished from Alcatraz (scripts/mk243.py imports this). Plates from scripts/plates243.py;
every shot carries an honest 'credit' (kind · source), drawn bottom left by the explainer's doku look."""
EV = {'june': ('open', 'june'), 'alcatraz': ('open', 'alcatraz'), 'block': ('open', 'block'), 'faces': ('open', 'faces'), 'soap': ('open', 'soap'), 'roof0': ('open', 'roof'),
      'later': ('open', 'later'), 'ended': ('open', 'ended'),
      'meant': ('rock', 'meant'), 'thirty': ('rock', 'thirty'),
      'frank': ('men', 'frank'), 'hundred': ('men', 'hundred'), 'louisiana': ('men', 'louisiana'), 'john': ('men', 'john'), 'family': ('men', 'family'), 'bread': ('men', 'bread'), 'fourth': ('men', 'fourth'),
      'account': ('plan', 'account'), 'six': ('plan', 'six'), 'cardboard': ('plan', 'cardboard'), 'accordion': ('plan', 'accordion'), 'corridor': ('plan', 'corridor'),
      'raincoats': ('plan', 'raincoats'), 'rivets': ('plan', 'rivets'), 'open1': ('plan', 'open'),
      'night0': ('night', 'night'), 'cement': ('night', 'cement'), 'wait': ('night', 'wait'), 'slide': ('night', 'slide'), 'fences': ('night', 'fences'), 'northeast': ('night', 'northeast'),
      'bellows': ('night', 'bellows'), 'ten': ('night', 'ten'), 'finally': ('night', 'finally'),
      'seven': ('morning', 'seven'), 'days': ('morning', 'days'), 'paddle': ('morning', 'paddle'), 'wallet': ('morning', 'wallet'), 'week': ('morning', 'week'), 'nothing': ('morning', 'nothing'),
      'seventeen': ('doubt', 'seventeen'), 'ever': ('doubt', 'ever'), 'scott': ('doubt', 'scott'), 'gloves': ('doubt', 'gloves'), 'delft': ('doubt', 'delft'), 'eleven': ('doubt', 'eleven'),
      'debris': ('doubt', 'debris'), 'christmas': ('doubt', 'christmas'), 'letter': ('doubt', 'letter'), 'inconclusive': ('doubt', 'inconclusive'),
      'less': ('end', 'less'), 'three': ('end', 'three'), 'marshals': ('end', 'marshals'), 'heads': ('end', 'heads'), 'lives': ('end', 'lives'), 'make': ('end', 'make')}
FBI, HABS, OSM, SCH = 'REAL PHOTO · FBI, 1962 (PD)', 'REAL PHOTO · HABS, LIBRARY OF CONGRESS (PD)', 'GRAPHIC · MAP DATA © OPENSTREETMAP CONTRIBUTORS', 'GRAPHIC · SCHEMATIC, NOT TO SCALE'
MUSEUM = 'REAL PHOTO · ESCAPE CELL AS SHOWN TODAY'
def sh(frm, img, zoom=(1.0, 1.08), focus=((.5, .5), (.5, .5)), fx=(), credit=''):
    return {'from': frm, 'img': img + '.jpg', 'zoom': list(zoom), 'focus': [list(focus[0]), list(focus[1])], 'fx': list(fx), 'credit': credit}
def lab(at, t, x=.5, y=.14, until=None):
    d = {'type': 'label', 'at': at, 'txt': t, 'x': x, 'y': y}
    if until: d['until'] = until
    return d
SHOTS = [
 # cold open, present tense
 sh(0, 'island', (1.0, 1.12), fx=[lab(.6, 'JUNE 11, 1962 · ALCATRAZ', y=.86)], credit='GRAPHIC · ALCATRAZ ISLAND, OSM COASTLINE'),
 sh('alcatraz-0.2', 'title', (1.02, 1.12), ((.45, .5), (.48, .48)), credit='REAL PHOTO · ALCATRAZ, MAY 1928 · HABS (PD)'),
 sh('block-0.4', 'cellnight', (1.05, 1.18), ((.5, .55), (.45, .62)), [lab('block', 'CELL BLOCK B · 9:30 PM', y=.12)], MUSEUM),
 sh('faces-0.3', 'heads', (1.0, 1.1), ((.55, .5), (.62, .45)), [lab('soap', 'SOAP · TOOTHPASTE · CONCRETE DUST · TOILET PAPER', y=.9)], FBI),
 sh('roof0-0.4', 'roof', (1.05, 1.16), ((.5, .5), (.5, .42)), credit=HABS),
 sh('later-1.6', 'island', (1.12, 1.25), credit='GRAPHIC · ALCATRAZ ISLAND, OSM COASTLINE'),
 sh('ended+0.3', 'title', (1.1, 1.2), ((.45, .5), (.45, .5)), [{'type': 'title', 'at': 'ended+0.5', 'until': 'meant-0.6', 'kicker': 'Wiki Roulette', 'txt': 'The men who vanished from Alcatraz'}],
    'REAL PHOTO · ALCATRAZ, MAY 1928 · HABS (PD)'),
 # the rock
 sh('meant-0.4', 'tower', (1.0, 1.1), ((.4, .5), (.36, .45)), [lab('meant+1.2', 'MAXIMUM SECURITY · SAN FRANCISCO BAY')], HABS),
 sh('thirty-0.6', 'bay', (1.0, 1.1), ((.5, .5), (.6, .55)), [lab('thirty+0.4', '1937 · TWO INMATES VANISH IN THE BAY', y=.12)], OSM),
 # the men
 sh('frank-0.4', 'morris', (1.05, 1.2), ((.45, .48), (.42, .44)), [lab('hundred', 'IQ 133 · TOP 2%', x=.72, y=.42)], 'REAL PHOTO · FBI MUGSHOT, 1960 (PD)'),
 sh('louisiana-0.6', 'morris', (1.25, 1.4), ((.42, .45), (.42, .5)), [lab('louisiana+1.5', 'ALCATRAZ · JANUARY 1960', x=.42, y=.9)], 'REAL PHOTO · FBI MUGSHOT, 1960 (PD)'),
 sh('john-0.4', 'brothers', (1.0, 1.1), fx=[lab('family+0.3', 'A FAMILY OF 13 CHILDREN', y=.1)], credit='REAL PHOTO · FBI MUGSHOTS, 1960–61 (PD)'),
 sh('bread-0.6', 'brothers', (1.2, 1.32), ((.66, .45), (.68, .45)), credit='REAL PHOTO · FBI MUGSHOTS, 1960–61 (PD)'),
 sh('fourth-0.4', 'pillow', (1.05, 1.15), ((.5, .5), (.45, .55)), [lab('fourth+0.6', 'ALLEN WEST · THE CELL NEXT DOOR')], MUSEUM),
 # the plan
 sh('account-0.4', 'route1', (1.25, 1.4), ((.3, .3), (.27, .28)), [lab('account+2.5', 'A FAN MOTOR, NEVER REPLACED', x=.5, y=.86)], SCH),
 sh('six-0.4', 'vent', (1.0, 1.12), ((.5, .55), (.5, .65)), [lab('six', 'SIX MONTHS OF DIGGING', y=.1)], MUSEUM),
 sh('cardboard-0.4', 'grid', (1.0, 1.1), ((.45, .5), (.42, .5)), [lab('cardboard+0.4', 'A FAKE VENT GRILLE, FOUND IN 1962', x=.45, y=.9)], 'REAL PHOTO · 1962 (PD)'),
 sh('corridor-0.6', 'corridor', (1.0, 1.15), ((.5, .5), (.5, .45)), [lab('corridor+0.3', 'THE UTILITY CORRIDOR')], 'REAL PHOTO · CHRISTIAN BRADFORD, CC BY-SA 2.0'),
 sh('raincoats-0.5', 'route1', (1.1, 1.25), ((.3, .35), (.3, .3)), [{'type': 'big', 'at': 'raincoats', 'txt': '50+', 'sub': 'raincoats · life vests · a 6 × 14 ft raft', 'side': 'right'}], SCH),
 sh('rivets-0.5', 'roof', (1.12, 1.25), ((.5, .5), (.55, .45)), [lab('open1-0.2', 'THE WAY OUT WAS OPEN')], HABS),
 # the night
 sh('night0-0.4', 'cellnight', (1.15, 1.28), ((.45, .6), (.45, .55)), [lab('night0+0.4', 'JUNE 11, 1962 · NIGHT')], MUSEUM),
 sh('cement-0.5', 'vent', (1.15, 1.3), ((.5, .65), (.5, .7)), [lab('cement+0.6', 'ALLEN WEST: THE GRILLE WON’T MOVE', y=.1)], MUSEUM),
 sh('wait-0.4', 'route2', (1.0, 1.06), credit=SCH),
 sh('slide-0.3', 'route2', (1.25, 1.4), ((.52, .55), (.56, .6)), credit=SCH),
 sh('fences-0.4', 'route3', (1.25, 1.4), ((.62, .72), (.72, .75)), credit=SCH),
 sh('northeast-0.4', 'power', (1.0, 1.12), ((.42, .52), (.4, .5)), [lab('northeast+1.2', 'NEAR THE POWER PLANT · A BLIND SPOT', y=.9)], HABS),
 sh('ten-0.6', 'night', (1.0, 1.0), ((.08, .5), (.32, .5)), credit='GRAPHIC · TIMES FROM THE FBI FILE AND DELFT STUDY'),
 sh('finally-0.4', 'island', (1.25, 1.1), credit='GRAPHIC · ALCATRAZ ISLAND, OSM COASTLINE'),
 # the morning
 sh('seven-0.4', 'heads', (1.2, 1.35), ((.66, .45), (.66, .42)), [lab('seven', 'JUNE 12 · 7:00 AM', y=.1)], FBI),
 sh('days-0.4', 'bay', (1.0, 1.06), fx=[lab('days', 'TEN DAYS · AIR, SEA AND LAND', y=.12)], credit=OSM),
 sh('paddle-0.6', 'finds', (1.25, 1.4), ((.6, .35), (.62, .38)), credit=OSM),
 sh('week-0.4', 'finds', (1.05, 1.0), ((.4, .45), (.45, .45)), credit=OSM),
 # the doubt
 sh('seventeen-0.4', 'years', (1.0, 1.0), ((.0, .5), (.25, .5)), credit='GRAPHIC · TIMELINE'),
 sh('ever-0.3', 'island', (1.0, 1.15), credit='GRAPHIC · ALCATRAZ ISLAND, OSM COASTLINE'),
 sh('scott-0.5', 'scott', (1.05, 1.15), ((.5, .5), (.45, .55)), credit=OSM),
 sh('delft-0.5', 'delft', (1.05, 1.18), ((.55, .5), (.6, .5)), [lab('eleven+0.4', 'START 11:30 PM · LAND NORTH OF THE BRIDGE', y=.9)], OSM),
 sh('christmas-0.5', 'brothers', (1.2, 1.35), ((.33, .45), (.33, .42)), [{'type': 'quote', 'at': 'christmas+1.8', 'txt': 'To Mother, from John. Merry Christmas.', 'who': 'card the Anglin family says arrived in 1962'}],
    'REAL PHOTO · FBI MUGSHOT, 1960 (PD)'),
 sh('letter-0.5', 'years', (1.0, 1.0), ((.72, .5), (.85, .5)), [lab('inconclusive-0.3', 'AUTHENTICITY: INCONCLUSIVE', y=.9)], 'GRAPHIC · TIMELINE'),
 # the end, the loop closes on the heads
 sh('less-0.4', 'tower', (1.1, 1.22), ((.36, .45), (.4, .5)), [{'type': 'big', 'at': 'three', 'txt': '$10 vs $3', 'size': 130, 'sub': 'per prisoner per day: Alcatraz vs. Atlanta · closed March 1963', 'side': 'right'}], HABS),
 sh('marshals-0.4', 'years', (1.0, 1.0), ((.85, .5), (1.0, .5)), credit='GRAPHIC · TIMELINE'),
 sh('heads-0.4', 'heads', (1.25, 1.0), ((.62, .45), (.5, .5)), credit=FBI),
 sh('make-0.4', 'island', (1.0, 1.08), credit='GRAPHIC · ALCATRAZ ISLAND, OSM COASTLINE'),
]
END = [{'type': 'label', 'at': 'make-0.2', 'txt': 'DID THEY MAKE IT? YES OR NO', 'x': .5, 'y': .86}]

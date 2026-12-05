"""Shot list and events for #240 Why Americans tip (scripts/mk240.py imports this). Events: name → (beat, word)."""
Y = '#ffc857'
EV = {'hook': ('hook', 'two'), 'waiter': ('hook', 'waiter'), 'changed': ('hook', 'changed'), 'rest': ('hook', 'rest'), 'kings': ('hook', 'kings'),
      'most': ('confused', 'feel'), 'survey': ('confused', 'survey'), 'third': ('confused', 'third'),
      'tudor': ('origins', 'tudor'), 'vails': ('origins', 'vails'), 'reached': ('origins', 'reached'), 'aristocratic': ('origins', 'aristocratic'),
      'railroads': ('pullman', 'railroads'), 'enslaved': ('pullman', 'enslaved'), 'african': ('pullman', 'african'), 'largest': ('pullman', 'largest'), 'model': ('pullman', 'model'),
      'employed': ('porter', 'employed'), 'minimum': ('porter', 'minimum'), 'tipsavg': ('porter', 'average'), 'pay34': ('porter', 'pay'), 'hours': ('porter', 'hours'), 'george': ('porter', 'george'), 'actually': ('porter', 'actually'),
      'scott': ('scott', 'scott'), 'cancer': ('scott', 'cancer'), 'master': ('scott', 'master'), 'math': ('scott', 'math'), 'saving': ('scott', 'saving'),
      'states6': ('bans', 'six'), 'first': ('bans', 'first'), 'didnt': ('bans', 'work'), 'ignored': ('bans', 'ignored'), 'gone': ('bans', 'gone'),
      'fought': ('union', 'fought'), 'brotherhood': ('union', 'brotherhood'), 'recognized': ('union', 'recognized'),
      'caught': ('law', 'caught'), 'credit': ('law', 'credit'), 'half': ('law', 'half'), 'froze': ('law', 'froze'), 'regular': ('law', 'regular'), 'gap': ('law', 'gap'), 'short': ('law', 'short'),
      'seven': ('states', 'seven'), 'alaska': ('states', 'alaska'), 'today': ('states', 'today'), 'median': ('states', 'median'),
      'reward': ('service', 'reward'), 'seventyseven': ('service', 'major'), 'cornell': ('service', 'cornell'), 'tenuous': ('service', 'tenuous'), 'tricks': ('service', 'tricks'), 'candy': ('service', 'candy'), 'smiley': ('service', 'smiley'),
      'left': ('creep', 'left'), 'screens': ('creep', 'screens'), 'ninetytwo': ('creep', 'sitdown'), 'coffee': ('creep', 'coffee'), 'oppose': ('creep', 'oppose'),
      'other': ('japan', 'other'), 'japan': ('japan', 'japan'), 'smile': ('japan', 'smile'),
      'really': ('end', 'really'), 'status': ('end', 'status'), 'nexttime': ('end', 'next'), 'comments': ('end', 'comments')}
def sh(frm, img, zoom=(1.02, 1.1), focus=((.5, .5), (.5, .5)), fx=()): return {'from': frm, 'img': img, 'zoom': list(zoom), 'focus': [list(focus[0]), list(focus[1])], 'fx': list(fx)}
def src(at, t): return {'type': 'src', 'at': at, 'txt': t}
SHOTS = [
 sh(0, 'diner.jpg', (1.0, 1.1), ((.6, .5), (.62, .5)), [{'type': 'big', 'at': 0.6, 'until': 'rest-0.3', 'txt': '$2.13', 'sub': 'per hour: federal minimum cash wage for tipped workers'}, src(1.0, 'U.S. Dept. of Labor; Congressional Research Service RL33348')]),
 sh('rest-0.3', 'check.jpg', (1.0, 1.15), ((.5, .55), (.6, .55))),
 sh('most-0.3', 'coffee.jpg', (1.0, 1.08), ((.4, .5), (.45, .5)), [{'type': 'title', 'at': 'most-0.2', 'until': 'survey-0.6', 'kicker': 'WIKI ROULETTE', 'txt': 'Why Americans tip'}, {'type': 'big', 'at': 'survey+1.0', 'until': 'third-0.6', 'txt': '72%', 'sub': 'say tipping is expected in more places than 5 years ago', 'side': 'right'}, {'type': 'big', 'at': 'third-0.2', 'txt': '34%', 'sub': "say it's easy to know whether to tip", 'side': 'right'}, src('survey', 'Pew Research Center, Nov 2023 (11,945 US adults)')]),
 sh('tudor-0.3', 'tudor.jpg', (1.0, 1.1), ((.5, .5), (.6, .5)), [{'type': 'label', 'at': 'vails', 'txt': '“VAILS” · TUDOR ENGLAND', 'x': .5, 'y': .12, 'color': Y}, src('tudor', 'Wikipedia: Gratuity')]),
 sh('reached-0.3', 'steamship.jpg', (1.0, 1.1), ((.4, .5), (.5, .45)), [{'type': 'label', 'at': 'reached+0.5', 'txt': 'USA · 1850s–1860s', 'x': .5, 'y': .12, 'color': Y}]),
 sh('railroads-0.3', 'train.jpg', (1.0, 1.12), ((.4, .55), (.55, .55))),
 sh('african-1.5', 'platform.jpg', (1.0, 1.1), ((.4, .5), (.5, .5)), [{'type': 'quote', 'at': 'largest-0.3', 'until': 'model-0.4', 'txt': 'the largest single employer of blacks in America', 'who': 'historian Thomas Fleming, on Pullman'}, src('largest', 'Wikipedia: Pullman porter')]),
 sh('model-0.3', 'porter.jpg', (1.0, 1.12), ((.4, .5), (.35, .5))),
 sh('employed-0.3', 'ledger.jpg', (1.0, 1.12), ((.5, .5), (.5, .45)), [{'type': 'bars', 'at': 'minimum-0.3', 'title': 'A PULLMAN PORTER’S MONTH, 1926', 'max': 80, 'hi': 1, 'items': [['Minimum wage', 72.5, '$72.50'], ['Tips (average)', 58.15, '$58.15'], ['Paid for meals, lodging, uniform', 33.82, '−$33.82']]}, src('employed', 'Wikipedia: Pullman porter')]),
 sh('hours-0.4', 'porter.jpg', (1.15, 1.3), ((.35, .45), (.3, .45)), [{'type': 'big', 'at': 'hours-0.2', 'until': 'george-0.4', 'txt': '~400 h', 'sub': 'of work per month', 'side': 'right'}]),
 sh('george-0.3', 'platform.jpg', (1.12, 1.25), ((.3, .5), (.4, .5)), [{'type': 'big', 'at': 'actually-0.6', 'txt': '362', 'sub': 'of 12,000 porters and waiters were actually named George', 'side': 'right'}]),
 sh('scott-0.4', 'book.jpg', (1.0, 1.12), ((.4, .5), (.6, .5)), [{'type': 'label', 'at': 'scott+0.4', 'until': 'cancer-0.6', 'txt': 'THE ITCHING PALM · 1916', 'x': .5, 'y': .12, 'color': Y}, {'type': 'quote', 'at': 'cancer-0.4', 'until': 'master2-0.8', 'txt': 'It is a cancer in the breast of democracy.', 'who': 'William R. Scott, The Itching Palm (1916)'}, src('scott', 'The Itching Palm, Project Gutenberg')]),
 sh('math-0.3', 'ledger.jpg', (1.12, 1.25), ((.5, .5), (.55, .5)), [{'type': 'big', 'at': 'saving', 'txt': '$2.5M', 'sub': 'a year Pullman saved through tips (Scott, 1916)'}]),
 sh('states6-0.3', 'legislature.jpg', (1.0, 1.1), ((.5, .5), (.5, .45)), [{'type': 'big', 'at': 'states6', 'until': 'didnt-0.4', 'txt': '6 states', 'sub': 'made tipping illegal · first: Washington, 1909', 'side': 'right', 'size': 120}, src('states6', 'Wikipedia: Gratuity; W. R. Scott (1916)')]),
 sh('didnt-0.3', 'waiter1910.jpg', (1.0, 1.12), ((.6, .5), (.7, .5)), [{'type': 'label', 'at': 'gone-0.4', 'txt': '1926: LAST BAN REPEALED', 'x': .5, 'y': .12, 'color': Y}]),
 sh('fought-0.3', 'union.jpg', (1.0, 1.12), ((.5, .5), (.6, .45)), [{'type': 'label', 'at': 'brotherhood', 'txt': 'BROTHERHOOD OF SLEEPING CAR PORTERS · 1925', 'x': .5, 'y': .12, 'color': Y}, src('brotherhood', 'Wikipedia: Pullman porter')]),
 sh('caught-0.3', 'capitol.jpg', (1.0, 1.1), ((.5, .5), (.5, .45)), [{'type': 'label', 'at': 'credit', 'until': 'froze-0.6', 'txt': '1966: THE “TIP CREDIT”', 'x': .5, 'y': .12, 'color': Y}, src('credit', 'Congressional Research Service RL33348')]),
 sh('froze-0.3', 'diner.jpg', (1.15, 1.28), ((.6, .5), (.65, .5)), [{'type': 'bars', 'at': 'regular-0.2', 'title': 'FEDERAL MINIMUM PER HOUR', 'max': 7.25, 'hi': 1, 'items': [['Regular minimum wage (since 2009)', 7.25, '$7.25'], ['Tipped cash wage (since 1991)', 2.13, '$2.13'], ['Tips must cover', 5.12, '$5.12']]}, src('regular', 'U.S. Department of Labor')]),
 sh('seven-0.3', 'legislature.jpg', (1.06, 1.18), ((.5, .5), (.5, .45)), [{'type': 'label', 'at': 'seven+0.3', 'txt': '7 STATES: FULL MINIMUM WAGE BEFORE TIPS', 'x': .5, 'y': .12, 'color': Y}, {'type': 'label', 'at': 'alaska+0.2', 'txt': 'AK · CA · MN · MT · NV · OR · WA', 'x': .5, 'y': .88, 'color': '#fff'}, src('seven', 'U.S. Dept. of Labor, tipped minimum wage by state (Nov 2026)')]),
 sh('today-0.3', 'counting.jpg', (1.0, 1.12), ((.5, .5), (.45, .5)), [{'type': 'big', 'at': 'median-0.3', 'txt': '$16.94', 'sub': 'median hourly pay of waiters, tips included (2025)', 'side': 'right'}, src('today', 'U.S. Bureau of Labor Statistics, Occupational Outlook Handbook')]),
 sh('reward-0.3', 'check.jpg', (1.1, 1.2), ((.5, .5), (.45, .55)), [{'type': 'big', 'at': 'seventyseven-0.5', 'until': 'cornell-0.5', 'txt': '77%', 'sub': 'say service quality is a major factor in their tip', 'side': 'right'}]),
 sh('cornell-0.3', 'research.jpg', (1.0, 1.12), ((.5, .5), (.5, .45)), [{'type': 'quote', 'at': 'tenuous-0.8', 'txt': 'Restaurant Tipping and Service Quality: A Tenuous Relationship', 'who': 'Michael Lynn, Cornell (2001), 14 studies'}]),
 sh('tricks-0.3', 'mints.jpg', (1.0, 1.12), ((.5, .5), (.45, .55)), [src('candy', 'Strohmetz et al. (2002); Rind & Bordia (1996), J. Applied Social Psychology')]),
 sh('left-0.3', 'kiosk.jpg', (1.0, 1.1), ((.5, .5), (.6, .45))),
 sh('ninetytwo-1.2', 'coffee.jpg', (1.1, 1.22), ((.5, .5), (.55, .45)), [{'type': 'bars', 'at': 'ninetytwo-0.6', 'title': 'ALWAYS OR OFTEN TIP (US, 2023)', 'max': 100, 'hi': 0, 'items': [['Sit-down restaurant', 92, '92%'], ['Coffee', 25, '25%']]}, {'type': 'label', 'at': 'oppose-0.2', 'txt': '40% OPPOSE SUGGESTED-TIP SCREENS', 'x': .5, 'y': .9, 'color': Y}, src('ninetytwo', 'Pew Research Center, Nov 2023')]),
 sh('other-0.3', 'japan.jpg', (1.0, 1.1), ((.4, .5), (.5, .5)), [{'type': 'label', 'at': 'japan+0.5', 'txt': 'JAPAN: TIPPING IS NOT CUSTOMARY', 'x': .5, 'y': .12, 'color': Y}, src('japan', 'Japan National Tourism Organization')]),
 sh('really-0.3', 'counting.jpg', (1.12, 1.25), ((.45, .5), (.5, .5))),
 sh('nexttime-0.3', 'kiosk.jpg', (1.12, 1.25), ((.6, .45), (.65, .4))),
 sh('comments-1.5', 'diner.jpg', (1.0, 1.06), ((.5, .5), (.5, .5))),
]
END = [{'type': 'label', 'at': 'comments-0.6', 'txt': 'Should America get rid of tipping? Yes or no \U0001f447', 'x': .5, 'y': .14, 'color': '#fff'}]
EV.update({'unam': ('unamerican', 'hated'), 'segrave': ('unamerican', 'segrave'), 'speed': ('pullman', 'speed'), 'fivemillion': ('scale1916', 'five'), 'iowa': ('bans', 'iowa'),
           'twenty20': ('law', 'twenty'), 'forty': ('law', 'forty'), 'epi': ('poverty', 'economic'), 'eighteen': ('poverty', 'eighteen'), 'fiftyseven': ('howmuch', 'fiftyseven'), 'split': ('howmuch', 'split'),
           'haircuts': ('creep', 'haircuts'), 'guide': ('japan', 'guide'), 'charges': ('end', 'charges')})
def _ins(after_from, *new):
    i = next(k for k, s in enumerate(SHOTS) if s['from'] == after_from); SHOTS[i + 1:i + 1] = list(new)
_ins('reached-0.3', sh('unam-0.3', 'waiter1910.jpg', (1.0, 1.12), ((.3, .5), (.4, .5))), sh('segrave-0.3', 'diner.jpg', (1.12, 1.25), ((.3, .5), (.35, .5)), [src('segrave', 'Kerry Segrave, Tipping: An American Social History of Gratuities (1998), via NPR')]))
_ins('african-1.5', sh('speed-0.3', 'book.jpg', (1.12, 1.25), ((.55, .5), (.6, .5)), [src('speed', 'NPR (2015), quoting John Speed (1902)')]))
_ins('math-0.3', sh('fivemillion-0.3', 'waiter1910.jpg', (1.1, 1.22), ((.5, .5), (.6, .5)), [{'type': 'big', 'at': 'fivemillion+0.5', 'txt': '$200–500M', 'sub': 'a year in tips, 1916 estimate', 'size': 110}]))
_ins('states6-0.3', sh('iowa-0.3', 'legislature.jpg', (1.12, 1.25), ((.5, .4), (.5, .5)), [{'type': 'label', 'at': 'iowa+0.3', 'txt': 'IOWA · SOUTH CAROLINA · TENNESSEE · 1915', 'x': .5, 'y': .12, 'color': Y}]))
_ins('caught-0.3', sh('twenty20-0.3', 'capitol.jpg', (1.12, 1.25), ((.5, .45), (.5, .5)), [{'type': 'bars', 'at': 'forty-0.5', 'title': 'SHARE OF MINIMUM WAGE TIPS MAY COVER', 'max': 50, 'hi': 2, 'items': [['1966', 50, '50%'], ['1980', 40, '40%'], ['1991', 50, '50%']]}]))
_ins('today-0.3', sh('epi-0.3', 'counting.jpg', (1.12, 1.25), ((.5, .5), (.55, .5)), [{'type': 'bars', 'at': 'epi+0.6', 'title': 'POVERTY RATE (EPI, 2014)', 'max': 20, 'hi': 0, 'items': [['Tipped workers', 12.8, '12.8%'], ['Other workers', 6.5, '6.5%']]}, src('epi', 'Economic Policy Institute (2014)')]),
     sh('eighteen-0.4', 'diner.jpg', (1.12, 1.25), ((.65, .5), (.7, .5)), [{'type': 'bars', 'at': 'eighteen-0.2', 'title': 'WAITERS & BARTENDERS IN POVERTY', 'max': 20, 'hi': 0, 'items': [['States with $2.13 wage', 18.0, '18.0%'], ['Full minimum before tips', 10.2, '10.2%']]}]))
_ins('tricks-0.3', sh('fiftyseven-0.3', 'check.jpg', (1.0, 1.1), ((.5, .5), (.55, .5)), [{'type': 'bars', 'at': 'fiftyseven+0.4', 'until': 'split-0.6', 'title': 'TIP FOR AN AVERAGE SIT-DOWN MEAL', 'max': 60, 'hi': 0, 'items': [['15% or less', 57, '57%'], ['20% or more', 25, '~25%'], ['Nothing', 2, '2%']]}, {'type': 'bars', 'at': 'split+0.3', 'title': 'TIPPING IS MORE OF …', 'max': 60, 'hi': 0, 'items': [['an obligation', 29, '29%'], ['a choice', 21, '21%'], ['it depends', 49, '49%']]}, src('fiftyseven', 'Pew Research Center, Nov 2023')]))
_ins('left-0.3', sh('haircuts-0.3', 'diner.jpg', (1.1, 1.2), ((.6, .5), (.7, .45))))
_ins('other-0.3', sh('guide-0.3', 'japan.jpg', (1.12, 1.25), ((.7, .5), (.75, .5))))
_ins('really-0.3', sh('charges-0.3', 'check.jpg', (1.1, 1.25), ((.45, .5), (.5, .45)), [{'type': 'big', 'at': 'charges+0.5', 'txt': '72%', 'sub': 'oppose automatic service charges', 'side': 'right'}]))
EV.update({'master2': ('scott', 'master'), 'strange': ('confused', 'strange'), 'meaning': ('end', 'meaning'), 'employed2': ('porter', 'maids')})
_ins('scott-0.4', sh('master2-0.4', 'union.jpg', (1.06, 1.18), ((.4, .5), (.5, .5)), [{'type': 'quote', 'at': 'master2-1.0', 'txt': 'as undemocratic as the relation of master and slave', 'who': 'William R. Scott, The Itching Palm (1916)'}]))
SHOTS[2:2] = [sh('strange-0.3', 'counting.jpg', (1.0, 1.1), ((.5, .5), (.45, .5)))]
_ins('really-0.3', sh('meaning-0.3', 'porter.jpg', (1.1, 1.2), ((.4, .5), (.45, .5))))

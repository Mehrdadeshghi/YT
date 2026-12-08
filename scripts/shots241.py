"""Shot list and events for #241 The FBI's secret phone company (scripts/mk241.py imports this). Events: name → (beat, word)."""
Y = '#ffc857'
EV = {'hook': ('hook', 'almost'), 'safest': ('hook', 'safest'), 'plan': ('hook', 'plan'), 'fbi0': ('hook', 'fbi'),
      'problem': ('problem', 'understand'), 'encrypted': ('problem', 'encrypted'), 'phantom': ('problem', 'phantom'), 'ramos': ('problem', 'ramos'), 'nine': ('problem', 'nine'), 'thousands': ('problem', 'thousands'),
      'invested': ('informant', 'invested'), 'anom': ('informant', 'anom'), 'deal': ('informant', 'deal'), 'hundred': ('informant', 'hundred'), 'idea': ('informant', 'idea'), 'beers': ('informant', 'beers'),
      'outside': ('tech', 'outside'), 'calculator': ('tech', 'calculator'), 'master': ('tech', 'master'), 'carbon': ('tech', 'carbon'),
      'test': ('beta', 'test'), 'fifty': ('beta', 'fifty'), 'realtime': ('beta', 'real'),
      'partner': ('lithuania', 'partner'), 'monday': ('lithuania', 'monday'), 'secret': ('lithuania', 'secret'), 'lithuania': ('lithuania', 'lithuania'), 'order': ('lithuania', 'order'),
      'sold': ('sales', 'sold'), 'designed': ('sales', 'designed'), 'seventeen': ('sales', 'thousand'), 'vouched': ('sales', 'vouched'), 'helped': ('sales', 'helped'), 'encrochat': ('sales', 'encrochat'), 'found': ('sales', 'found'),
      'ayik': ('ayik', 'ayik'), 'undercover': ('ayik', 'undercover'), 'public': ('ayik', 'public'), 'istanbul': ('ayik', 'istanbul'),
      'twelve': ('scale', 'twelve'), 'germany': ('scale', 'germany'), 'million27': ('scale', 'million'), 'pineapples': ('scale', 'pineapples'), 'threats': ('scale', 'threats'),
      'warning': ('leak', 'warning'), 'scam': ('leak', 'scam'), 'deadline': ('leak', 'deadline'),
      'june': ('raids', 'june'), 'eighthundred': ('raids', 'arrests'), 'cocaine': ('raids', 'cocaine'), 'europol': ('raids', 'europol'),
      'prosecutor': ('quotes', 'prosecutor'), 'beacons': ('quotes', 'beacons'), 'handcuffed': ('quotes', 'handcuffed'),
      'cases': ('after', 'cases'), 'combined': ('after', 'combined'), 'extradited': ('after', 'extradited'),
      'cheered': ('ethics', 'cheered'), 'coopted': ('ethics', 'coopted'), 'never': ('ethics', 'never'), 'highest': ('ethics', 'highest'),
      'biggest': ('end', 'biggest'), 'brilliant': ('end', 'brilliant'), 'comments': ('end', 'comments')}
def sh(frm, img, zoom=(1.02, 1.1), focus=((.5, .5), (.5, .5)), fx=()): return {'from': frm, 'img': img, 'zoom': list(zoom), 'focus': [list(focus[0]), list(focus[1])], 'fx': list(fx)}
def src(at, t): return {'type': 'src', 'at': at, 'txt': t}
def lab(at, t, y=.12, until=None, c=Y):
    d = {'type': 'label', 'at': at, 'txt': t, 'x': .5, 'y': y, 'color': c}
    if until: d['until'] = until
    return d
SHOTS = [
 sh(0, 'calc.jpg', (1.0, 1.15), ((.5, .5), (.5, .45))),
 sh('plan-0.3', 'lounge.jpg', (1.0, 1.1), ((.5, .5), (.45, .5))),
 sh('fbi0-0.6', 'ops.jpg', (1.0, 1.12), ((.5, .4), (.5, .45))),
 sh('problem-0.3', 'stream.jpg', (1.0, 1.1), ((.4, .5), (.5, .5)), [{'type': 'title', 'at': 'problem-0.2', 'until': 'encrypted-0.3', 'kicker': 'WIKI ROULETTE', 'txt': "The FBI's secret phone company"}]),
 sh('phantom-0.3', 'office.jpg', (1.0, 1.12), ((.5, .5), (.55, .55)), [lab('phantom+0.4', 'PHANTOM SECURE · CEO ARRESTED 7 MARCH 2018', until='nine-0.4'), {'type': 'big', 'at': 'nine-0.2', 'txt': '9 years', 'sub': 'in prison and $80 million forfeited', 'size': 120}, src('ramos', 'U.S. Attorney S.D. California, 8 June 2021')]),
 sh('thousands-0.3', 'lounge.jpg', (1.12, 1.25), ((.4, .5), (.45, .55))),
 sh('invested-0.3', 'handover.jpg', (1.0, 1.12), ((.5, .5), (.5, .45)), [{'type': 'quote', 'at': 'invested', 'until': 'deal-0.4', 'txt': 'had invested a substantial amount of money into the development of a new hardened encrypted device', 'who': 'FBI affidavit (Nicholas Cheviron)'}]),
 sh('deal-0.3', 'handover.jpg', (1.15, 1.3), ((.45, .5), (.5, .5)), [{'type': 'bars', 'at': 'hundred-0.4', 'title': 'WHAT THE INFORMANT GOT', 'max': 120000, 'hi': 0, 'items': [['Payment', 120000, '$120,000'], ['Expenses', 59000, '$59,000']]}, lab('hundred+2.5', '+ THE CHANCE OF A LIGHTER SENTENCE', y=.88), src('hundred', 'FBI affidavit, via The Register and Reuters (June 2021)')]),
 sh('idea-0.3', 'ops.jpg', (1.12, 1.25), ((.3, .5), (.35, .5)), [{'type': 'quote', 'at': 'beers-1.6', 'txt': 'Some of the best ideas come over a couple of beers.', 'who': 'Reece Kershaw, Australian Federal Police'}]),
 sh('outside-0.3', 'calc.jpg', (1.15, 1.35), ((.6, .5), (.62, .45)), [lab('calculator', 'ONLY A CALCULATOR ON THE HOME SCREEN', until='master-0.4')]),
 sh('master-0.3', 'blueprint.jpg', (1.0, 1.12), ((.4, .5), (.55, .5)), [{'type': 'quote', 'at': 'carbon-0.4', 'txt': 'like a blind carbon copy function in an email', 'who': 'U.S. Department of Justice'}, src('carbon', 'U.S. Attorney S.D. California, 8 June 2021')]),
 sh('test-0.3', 'yacht.jpg', (1.0, 1.08), ((.5, .5), (.55, .5)), [{'type': 'big', 'at': 'fifty-0.3', 'txt': '50 phones', 'sub': 'test run in Australia, October 2018', 'size': 120, 'side': 'right'}, src('fifty', 'The Register; Reuters; Wikipedia')]),
 sh('partner-0.3', 'server.jpg', (1.0, 1.12), ((.6, .5), (.7, .45)), [lab('monday', 'COPIES TO THE FBI: MON · WED · FRI', until='secret-0.4')]),
 sh('secret-0.3', 'server.jpg', (1.15, 1.3), ((.7, .45), (.72, .4)), [{'type': 'big', 'at': 'lithuania-0.2', 'txt': 'Lithuania', 'sub': 'the secret third country, revealed in 2023', 'size': 120}, src('lithuania', '404 Media (Joseph Cox), 11 Sept 2023')]),
 sh('sold-0.3', 'lounge.jpg', (1.0, 1.1), ((.5, .5), (.55, .5)), [{'type': 'quote', 'at': 'designed', 'until': 'seventeen-0.4', 'txt': 'designed by criminals for criminals', 'who': 'how distributors marketed ANOM (U.S. DOJ)'}, {'type': 'big', 'at': 'seventeen-0.2', 'txt': '$1,700', 'sub': 'per phone, six-month subscription', 'side': 'right'}]),
 sh('helped-0.3', 'office.jpg', (1.12, 1.25), ((.4, .5), (.45, .55)), [lab('encrochat', 'ENCROCHAT 2020 · SKY ECC 2021: TAKEN DOWN')]),
 sh('ayik-0.3', 'yacht.jpg', (1.08, 1.2), ((.5, .45), (.45, .45)), [lab('ayik+0.3', 'HAKAN AYIK · UNWITTING PROMOTER', until='public-0.4'), src('ayik', 'Wikipedia: Hakan Ayik; Australian Federal Police')]),
 sh('public-0.3', 'press.jpg', (1.0, 1.1), ((.5, .5), (.5, .45)), [lab('istanbul', 'ARRESTED IN ISTANBUL · NOVEMBER 2023')]),
 sh('twelve-0.3', 'worldmap.jpg', (1.0, 1.15), ((.5, .5), (.55, .4)), [{'type': 'big', 'at': 'twelve+0.2', 'until': 'germany-0.4', 'txt': '12,000+', 'sub': 'phones · 300+ criminal groups · 100+ countries'}, lab('germany', 'TOP: GERMANY · NETHERLANDS · SPAIN · AUSTRALIA · SERBIA', y=.9, until='million27-0.6'), src('twelve', 'U.S. DOJ, 8 June 2021; affidavit via NPR')]),
 sh('million27-0.4', 'stream.jpg', (1.0, 1.12), ((.4, .5), (.6, .5)), [{'type': 'big', 'at': 'million27-0.2', 'until': 'pineapples-0.6', 'txt': '27M', 'sub': 'messages · 400,000+ photos'}]),
 sh('pineapples-0.6', 'port.jpg', (1.0, 1.15), ((.3, .55), (.25, .6)), [lab('threats', '150+ THREATS TO LIFE STOPPED', y=.88), src('pineapples', 'U.S. Attorney S.D. California, 8 June 2021')]),
 sh('warning-0.3', 'eye.jpg', (1.0, 1.1), ((.5, .4), (.5, .45)), [lab('scam', '29 MARCH 2021: BLOG CALLS ANOM A SCAM', until='deadline-1.5')]),
 sh('deadline-2.0', 'server.jpg', (1.0, 1.1), ((.5, .5), (.55, .5)), [{'type': 'big', 'at': 'deadline-1.5', 'txt': '7 June', 'sub': '2021: the Lithuanian court order runs out', 'size': 120}]),
 sh('june-0.3', 'raid.jpg', (1.0, 1.12), ((.5, .5), (.55, .45)), [{'type': 'big', 'at': 'eighthundred-0.3', 'until': 'cocaine-0.4', 'txt': '800', 'sub': 'arrests · 9,000+ officers · 700+ searches', 'side': 'right'}]),
 sh('cocaine-0.4', 'seized.jpg', (1.0, 1.12), ((.5, .5), (.5, .45)), [{'type': 'bars', 'at': 'cocaine-0.2', 'until': 'europol-0.6', 'title': 'SEIZED, 7–8 JUNE 2021 (TONS)', 'max': 22, 'hi': 0, 'items': [['Cocaine', 8, '8+'], ['Cannabis', 22, '22']]}, {'type': 'big', 'at': 'cocaine+3.0', 'until': 'europol-0.6', 'txt': '$48M+', 'sub': 'in cash and cryptocurrency', 'side': 'right'}, lab('europol', '“BIGGEST EVER” OPERATION AGAINST ENCRYPTED COMMUNICATION — EUROPOL', y=.88), src('cocaine', 'U.S. DOJ; Europol (June 2021)')]),
 sh('prosecutor-0.3', 'calc.jpg', (1.05, 1.2), ((.55, .5), (.6, .5)), [{'type': 'quote', 'at': 'beacons-2.5', 'until': 'handcuffed-1.2', 'txt': 'the very devices that these criminals were using to hide from law enforcement were actually beacons for law enforcement', 'who': 'Randy Grossman, U.S. Attorney (acting)'}]),
 sh('handcuffed-1.0', 'press.jpg', (1.12, 1.25), ((.5, .45), (.5, .4)), [{'type': 'quote', 'at': 'handcuffed-0.6', 'txt': 'they have handcuffed each other by endorsing and trusting AN0M', 'who': 'Reece Kershaw, Australian Federal Police'}]),
 sh('cases-0.3', 'court.jpg', (1.0, 1.1), ((.5, .5), (.45, .5)), [{'type': 'big', 'at': 'combined-0.4', 'txt': '307 years', 'sub': 'combined sentences, 63 people, Australia (June 2024)', 'size': 110}, src('cases', 'Australian Federal Police, 27 June 2024; U.S. DOJ')]),
 sh('cheered-0.3', 'eye.jpg', (1.06, 1.18), ((.5, .45), (.5, .4)), [{'type': 'quote', 'at': 'coopted-0.6', 'until': 'never-0.5', 'txt': 'secretly co-opted a country in Europe in an attempt to circumvent our privacy laws', 'who': 'Patrick Griffin, defense lawyer (404 Media)'}]),
 sh('never-0.3', 'court.jpg', (1.12, 1.25), ((.6, .5), (.65, .5)), [lab('highest', "AUSTRALIA'S HIGH COURT UPHELD THE EVIDENCE · OCT 2025")]),
 sh('biggest-0.3', 'calc.jpg', (1.0, 1.08), ((.5, .5), (.5, .5))),
 sh('brilliant-0.3', 'calc.jpg', (1.08, 1.12), ((.5, .5), (.5, .5))),
]
END = [{'type': 'label', 'at': 'comments-0.6', 'txt': 'Brilliant police work or a dangerous shortcut? \U0001f447', 'x': .5, 'y': .14, 'color': '#fff'}]
EV.update({'e2e': ('e2e', 'matter'), 'noise': ('e2e', 'noise'), 'lock': ('e2e', 'lock'), 'theater': ('tech', 'theater'), 'tripled': ('sales', 'tripled'), 'wipe': ('sales', 'wipe'), 'spain': ('scale', 'seizure'),
           'ironside': ('ironside', 'ironside'), 'raidday': ('ironside', 'raid'), 'sandiego': ('ironside', 'san'), 'labs': ('raids', 'labs'), 'house': ('after', 'house')})
def _ins(after_from, *new):
    i = next(k for k, s in enumerate(SHOTS) if s['from'] == after_from); SHOTS[i + 1:i + 1] = list(new)
_ins('thousands-0.3', sh('e2e-0.3', 'blueprint.jpg', (1.08, 1.2), ((.3, .5), (.25, .5)), [lab('noise-0.6', 'END-TO-END ENCRYPTION: POLICE SEE ONLY NOISE')]), sh('lock-1.2', 'calc.jpg', (1.1, 1.25), ((.45, .5), (.5, .45))))
_ins('master-0.3', sh('theater-1.5', 'blueprint.jpg', (1.12, 1.28), ((.4, .5), (.35, .5)), [{'type': 'quote', 'at': 'theater-0.6', 'txt': 'quite amusing security theater', 'who': 'GrapheneOS developer, on the calculator trick'}]))
_ins('helped-0.3', sh('tripled-0.3', 'lounge.jpg', (1.12, 1.25), ((.55, .5), (.6, .5)), [lab('tripled', 'AFTER SKY ECC FELL: SALES TRIPLED', until='wipe-0.4'), lab('wipe', 'DISTRIBUTORS HANDLED “WIPE REQUESTS”', y=.88)]))
_ins('pineapples-0.6', sh('spain-0.3', 'port.jpg', (1.12, 1.3), ((.25, .6), (.2, .62)), [{'type': 'big', 'at': 'spain+0.6', 'txt': '1,595 kg', 'sub': 'of cocaine in pineapples · Spain, 12 May 2021', 'size': 120, 'side': 'right'}]))
_ins('cocaine-0.4', sh('labs-0.3', 'seized.jpg', (1.12, 1.25), ((.4, .5), (.45, .5)), [lab('labs', '50+ DRUG LABS · 2 TONS OF METH AND AMPHETAMINE')]),
     sh('ironside-0.3', 'raid.jpg', (1.12, 1.25), ((.5, .5), (.45, .45)), [lab('ironside+0.3', 'AUSTRALIA: OPERATION IRONSIDE', until='raidday-0.4'), {'type': 'bars', 'at': 'raidday-0.2', 'title': 'AUSTRALIA, RAID DAY', 'max': 526, 'hi': 0, 'items': [['Arrested', 224, '224'], ['Charges', 526, '526'], ['Weapons', 104, '104'], ['Threats to kill acted on', 20, '20']]}, src('ironside', 'Australian Federal Police, 8 June 2021')]),
     sh('sandiego-0.3', 'court.jpg', (1.08, 1.2), ((.5, .5), (.55, .5)), [lab('sandiego+0.5', '17 DISTRIBUTORS CHARGED · 8 DETAINED THAT NIGHT')]))
_ins('cases-0.3', sh('house-2.2', 'yacht.jpg', (1.15, 1.3), ((.5, .5), (.55, .5)), [{'type': 'quote', 'at': 'house-1.5', 'txt': "I can take going to jail, but don't take my house.", 'who': 'an ANOM offender, quoted by the Australian Federal Police'}]))
EV.update({'facebook': ('ayik', 'facebook'), 'trustit': ('scale', 'trust'), 'affidavit2': ('leak', 'affidavit'), 'tetris': ('ethics', 'tetris'), 'question': ('end', 'question')})
_ins('cases-0.3', sh('extradited-0.6', 'press.jpg', (1.12, 1.25), ((.4, .5), (.45, .5)), [lab('extradited', 'USA: ALL 8 EXTRADITED DISTRIBUTORS PLEADED GUILTY')]))
_ins('spain-0.3', sh('trustit-0.6', 'handover.jpg', (1.1, 1.22), ((.5, .5), (.55, .5))))
_ins('deadline-2.0', sh('affidavit2-0.3', 'worldmap.jpg', (1.12, 1.25), ((.5, .45), (.45, .4)), [{'type': 'big', 'at': 'affidavit2+1.5', 'txt': '~9,000', 'sub': 'active ANOM phones, May 2021 (of ~11,800)', 'side': 'right'}]))
_ins('never-0.3', sh('tetris-0.4', 'blueprint.jpg', (1.12, 1.25), ((.6, .5), (.65, .5)), [lab('tetris', '“LEGAL TETRIS”', until='highest-0.5'), src('tetris', 'Lawfare: Legal Tetris and the FBI\'s ANOM program')]))
_ins('biggest-0.3', sh('question-0.3', 'eye.jpg', (1.08, 1.18), ((.5, .45), (.5, .4))))

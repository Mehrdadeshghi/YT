#!/usr/bin/env python3
"""#244 The ring on your finger — 3-min 16:9 Blender film (owner 14.12.2026: his own five-sequence script, Nile / Rome / 1477 /
1944 / Tehran, "aber auf englisch"; look like #243's 3D shots). Narrator + two spoken character lines (segment "voice" =
own Gemini voice, see gemini_tts.Take). The audio comes from the normal hf-render pipeline (plain doku explainer as a carrier);
the 3D shots are timed on its Whisper words and replace every frame (scripts/ring3d/).
Sources (en.wikipedia, 14.12.2026): Engagement ring (Egypt only a legend, reliable history from Rome; 2nd c. BC iron + gold rings;
vena amoris via Aulus Gellius, popularised by Swinburne 1686; Maximilian 1477 first well-documented diamond engagement ring, then the
rich followed), Mary of Burgundy (b. 13 Feb 1457, married Ghent 19 Aug 1477, she 20, he two years younger), Wedding ring (contract
between families / earnest money; UK 1942 utility rings 9 carat, max two pennyweights ≈ 3 g; US/Canada rings first only for wives, both
spouses in the 20th c.; gold, platinum …; Germany/Austria, Poland, Russia right hand)."""
import json
def seg(text, de, es, fr, **kw): return dict(at=0.15, text=text, cap=text, de=de, es=es, fr=fr, **kw)
AMENI = dict(voice='Puck', style='A young man in love, speaking softly and intimately to his bride at dusk by a river, almost a whisper, warm, slow.')
MARCUS = dict(voice='Orus', style='A Roman nobleman at a formal betrothal, firm, solemn and dignified, unhurried, speaking to his bride in front of her father.')
S = []
S.append(('nile', [
  seg("Look at your left hand. Maybe there's a small circle on the fourth finger. Where did it come from?",
      "Schau auf deine linke Hand. Vielleicht sitzt dort ein kleiner Kreis am vierten Finger. Woher kommt er?",
      "Mira tu mano izquierda. Quizá hay un pequeño círculo en el cuarto dedo. ¿De dónde viene?",
      "Regarde ta main gauche. Il y a peut-être un petit cercle à l'annulaire. D'où vient-il ?"),
  seg("Legend says it began on the Nile, with a ring of twisted reeds.",
      "Der Legende nach begann es am Nil, mit einem Ring aus geflochtenem Schilf.",
      "Cuenta la leyenda que empezó en el Nilo, con un anillo de juncos trenzados.",
      "La légende dit que tout a commencé sur le Nil, avec un anneau de roseaux tressés."),
  seg("It has no beginning and no end. Just like our tomorrows.",
      "Er hat keinen Anfang und kein Ende. Genau wie unsere Zukunft.",
      "No tiene principio ni fin. Igual que nuestros mañanas.",
      "Il n'a ni début ni fin. Comme nos lendemains.", **AMENI),
  seg("It's a beautiful story, but only a legend. Historians can trace the ring reliably back to one place: ancient Rome.",
      "Eine schöne Geschichte, aber nur eine Legende. Verlässlich zurückverfolgen lässt sich der Ring bis an einen Ort: das alte Rom.",
      "Es una historia preciosa, pero solo una leyenda. Los historiadores pueden rastrear el anillo con certeza hasta un lugar: la antigua Roma.",
      "C'est une belle histoire, mais seulement une légende. Les historiens peuvent remonter avec certitude jusqu'à un seul endroit : la Rome antique.")]))
S.append(('rome', [
  seg("A Roman bride-to-be could receive two rings: one of gold, to wear in public, and one of iron, to wear at home while she ran the household.",
      "Eine römische Braut konnte zwei Ringe bekommen: einen aus Gold für die Öffentlichkeit und einen aus Eisen für zu Hause, während sie den Haushalt führte.",
      "Una prometida romana podía recibir dos anillos: uno de oro, para llevar en público, y uno de hierro, para llevar en casa mientras llevaba el hogar.",
      "Une fiancée romaine pouvait recevoir deux anneaux : un en or, à porter en public, et un en fer, à porter à la maison pendant qu'elle tenait le foyer."),
  seg("From this hour, my house is your house. This iron is the sign of our promise.",
      "Von dieser Stunde an ist mein Haus dein Haus. Dieses Eisen ist das Zeichen unseres Versprechens.",
      "Desde esta hora, mi casa es tu casa. Este hierro es la señal de nuestra promesa.",
      "À partir de cette heure, ma maison est ta maison. Ce fer est le signe de notre promesse.", **MARCUS),
  seg("Back then, a ring was less about love than about a contract between two families.",
      "Damals ging es bei einem Ring weniger um Liebe als um einen Vertrag zwischen zwei Familien.",
      "Entonces, un anillo tenía menos que ver con el amor que con un contrato entre dos familias.",
      "À l'époque, un anneau parlait moins d'amour que d'un contrat entre deux familles."),
  seg("And the finger? An old idea passed on by a Roman writer: a vein, the vena amoris, the vein of love, running from this finger straight to the heart.",
      "Und der Finger? Eine alte Idee, überliefert von einem römischen Autor: eine Ader, die Vena amoris, die Liebesader, die von diesem Finger direkt zum Herzen führt.",
      "¿Y el dedo? Una vieja idea transmitida por un escritor romano: una vena, la vena amoris, la vena del amor, que va de este dedo directo al corazón.",
      "Et le doigt ? Une vieille idée transmise par un écrivain romain : une veine, la vena amoris, la veine de l'amour, qui irait de ce doigt droit au cœur."),
  seg("It was still being repeated in sixteen eighty-six.",
      "Noch 1686 wurde sie wiederholt.",
      "Todavía se repetía en 1686.",
      "On la répétait encore en 1686.")]))
S.append(('gent', [
  seg("Fourteen seventy-seven. A goldsmith sets small diamonds into a band of heavy gold.",
      "1477. Ein Goldschmied setzt kleine Diamanten in einen schweren Goldring.",
      "1477. Un orfebre engasta pequeños diamantes en un aro de oro macizo.",
      "1477. Un orfèvre sertit de petits diamants dans un anneau d'or massif."),
  seg("It's for Archduke Maximilian of Austria. He is eighteen. His bride, Mary of Burgundy, is twenty.",
      "Er ist für Erzherzog Maximilian von Österreich. Er ist achtzehn. Seine Braut, Maria von Burgund, ist zwanzig.",
      "Es para el archiduque Maximiliano de Austria. Él tiene dieciocho años. Su novia, María de Borgoña, tiene veinte.",
      "Il est pour l'archiduc Maximilien d'Autriche. Il a dix-huit ans. Sa fiancée, Marie de Bourgogne, en a vingt."),
  seg("It's the first well-documented diamond engagement ring. They married in Ghent on the nineteenth of August, and after them, the rich and powerful wanted diamonds too.",
      "Es ist der erste gut belegte Verlobungsring mit Diamanten. Am neunzehnten August heirateten sie in Gent, und nach ihnen wollten auch die Reichen und Mächtigen Diamanten.",
      "Es el primer anillo de compromiso con diamantes bien documentado. Se casaron en Gante el diecinueve de agosto, y después de ellos, los ricos y poderosos también quisieron diamantes.",
      "C'est la première bague de fiançailles en diamants bien documentée. Ils se sont mariés à Gand le dix-neuf août, et après eux, les riches et les puissants ont voulu des diamants eux aussi.")]))
S.append(('war', [
  seg("Nineteen forty-four. Even the war reached the ring.",
      "1944. Sogar der Krieg erreichte den Ring.",
      "1944. Hasta la guerra llegó al anillo.",
      "1944. Même la guerre a touché l'anneau."),
  seg("In Britain, from nineteen forty-two, wartime rules allowed wedding rings of only nine-carat gold, barely three grams.",
      "In Großbritannien erlaubten Kriegsregeln ab 1942 nur Eheringe aus neunkarätigem Gold, kaum drei Gramm schwer.",
      "En Gran Bretaña, desde 1942, las normas de guerra solo permitían alianzas de oro de nueve quilates, de apenas tres gramos.",
      "En Grande-Bretagne, à partir de 1942, les règles de guerre n'autorisaient que des alliances en or neuf carats, à peine trois grammes."),
  seg("In America, rings had long been worn only by wives. In the twentieth century, husbands began wearing them too.",
      "In Amerika trugen lange nur die Ehefrauen Ringe. Im zwanzigsten Jahrhundert begannen auch die Ehemänner, sie zu tragen.",
      "En Estados Unidos, durante mucho tiempo solo las esposas llevaban anillo. En el siglo veinte, los maridos empezaron a llevarlo también.",
      "En Amérique, longtemps, seules les épouses portaient une alliance. Au vingtième siècle, les maris ont commencé à en porter aussi.")]))
S.append(('today', [
  seg("Today, two people wear the same kind of ring: platinum, on the left hand.",
      "Heute tragen zwei Menschen die gleiche Art von Ring: Platin, an der linken Hand.",
      "Hoy, dos personas llevan el mismo tipo de anillo: de platino, en la mano izquierda.",
      "Aujourd'hui, deux personnes portent le même genre d'alliance : en platine, à la main gauche."),
  seg("Their son barely looks up. For him, it's just normal.",
      "Ihr Sohn schaut kaum auf. Für ihn ist das ganz normal.",
      "Su hijo apenas levanta la vista. Para él, es lo normal.",
      "Leur fils lève à peine les yeux. Pour lui, c'est normal."),
  seg("But not everywhere. In Germany, Poland and Russia, the wedding ring goes on the right hand.",
      "Aber nicht überall. In Deutschland, Polen und Russland trägt man den Ehering rechts.",
      "Pero no en todas partes. En Alemania, Polonia y Rusia, la alianza va en la mano derecha.",
      "Mais pas partout. En Allemagne, en Pologne et en Russie, l'alliance se porte à la main droite."),
  seg("From reeds to iron, gold and platinum, the shape never changed. No beginning. No end.",
      "Von Schilf zu Eisen, Gold und Platin: Die Form hat sich nie verändert. Kein Anfang. Kein Ende.",
      "De juncos a hierro, oro y platino, la forma nunca cambió. Sin principio. Sin fin.",
      "Des roseaux au fer, à l'or et au platine, la forme n'a jamais changé. Pas de début. Pas de fin."),
  seg("Which hand is yours on, left or right? Tell us in the comments, and subscribe.",
      "An welcher Hand trägst du deinen, links oder rechts? Schreib es in die Kommentare und abonniere.",
      "¿En qué mano llevas el tuyo, izquierda o derecha? Dínoslo en los comentarios y suscríbete.",
      "À quelle main portes-tu la tienne, gauche ou droite ? Dis-le-nous en commentaire, et abonne-toi.")]))

for b, vs in S[1:]: vs[0]['gap'] = 1.6   # a breath between the eras for the 3D establishing shots
E = {'ep': 244, 'title': 'The ring on your finger', 'format': 'longform', 'look': 'doku-simpl', 'wide': True, 'engine': 'hyperframes',
     'voice': 'gemini', 'gemini_voice': 'Charon', 'gemini_wpm': 120, 'speed': 1.0,
     'gemini_style': 'A calm, warm documentary narrator telling the history of an everyday object, recorded close to the mic. Unhurried, '
                     'gentle wonder, short pauses between sentences; never dramatic, never an announcer, no hype.',
     'mood': 'calm', 'prog': 0, 'langs': ['en', 'de', 'es', 'fr'], 'hook': [], 'cta': {'q': 'Which hand?', 'a': 'left', 'b': 'right'},
     'vo_open': [], 'scenes': [{'dur': 1.0, 'beat': b, 'vo': v, 'hf': {'tpl': 'plain', 'name': b}} for b, v in S],
     'photos': [{'id': 'music', 'audio': 'File:Satie - Gnossienne 1.ogg', 'from': 0, 'len': 218, 'gain': 3.5}],
     'hf': {'style': 'doku', 'custom': 'hf_real'}, 'real': {'events': {}, 'cues': []}, 'hf_open': {'tpl': 'plain', 'name': 'open'}}
open('episodes/244.json', 'w').write(json.dumps(E, indent=1, ensure_ascii=False) + '\n')
print(sum(len(v['text'].split()) for _, vs in S for v in vs), 'words')

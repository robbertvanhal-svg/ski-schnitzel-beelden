"""De gesproken zinnen van de lange Reiteralm-film: (id, Duits, [ondertitel per zin]). Schrijft zinnen.json."""
import json, os
Z = [
 ('01', "Hawidere! Kennst du den Berg, für den zweiundneunzig Leute ihr Geld zusammengelegt haben?", ["Goeiedag!", "Ken jij de berg waarvoor 92 mensen hun geld bij elkaar legden?"]),
 ('02', "Das ist die Reiteralm! Heute zeige ich dir alles: die Geschichte, die Lifte, die Pisten, und die Hütten!", ["Dat is de Reiteralm!", "Vandaag laat ik je alles zien: de geschiedenis, de liften, de pistes en de hutten!"]),
 ('03', "Und am Schluss fahre ich die steilste Piste. Achtzig Prozent! Ich habe keine Angst. Nur Hunger.", ["En op het einde ski ik de steilste piste.", "Tachtig procent!", "Ik ben niet bang.", "Ik heb alleen honger."]),
 ('04', "Wir reisen zurück, ins Jahr neunzehnhundertachtundzwanzig. Auf der Reiteralm steht die erste Skihütte, und es gibt gleich ein Rennen!", ["We reizen terug, naar het jaar 1928.", "Op de Reiteralm staat de eerste skihut, en er is meteen een wedstrijd!"]),
 ('05', "Nur einen Lift gibt es noch nicht. Also zuerst zu Fuß hinauf! Danach bist du müde. Und dann musst du noch gewinnen!", ["Alleen een lift is er nog niet.", "Dus eerst te voet naar boven!", "Daarna ben je moe.", "En dan moet je nog winnen!"]),
 ('06', "Im März neunzehnhunderteinundsiebzig ist es so weit. In einem Hotel in Pichl gründen zweiundneunzig Leute eine Liftgesellschaft.", ["In maart 1971 is het zover.", "In een hotel in Pichl richten 92 mensen een liftmaatschappij op."]),
 ('07', "Viereinhalb Millionen Schilling kommen zusammen! Manche nehmen dafür sogar einen Kredit auf.", ["Vierenhalf miljoen schilling komt er samen!", "Sommigen nemen er zelfs een lening voor."]),
 ('08', "Und nur neun Monate später, kurz vor Weihnachten, fährt der erste Sessellift! Zwei Plätze. Einer für mich, und einer für die Jause.", ["En maar negen maanden later, vlak voor kerst, rijdt de eerste stoeltjeslift!", "Twee plaatsen.", "Eén voor mij en één voor mijn boterhammen."]),
 ('09', "Dann geht es schnell. Neunzehnhundertachtzig kommt die erste Gondel. Und im Dezember zweitausendsechs kommt der Weltcup!", ["Dan gaat het snel.", "In 1980 komt de eerste gondel.", "En in december 2006 komt de wereldbeker!"]),
 ('10', "Woanders ist es zu warm. Aber auf der Reiteralm liegt Schnee! Drei Rennen in einer Woche, und zweimal gewinnt Österreich!", ["Op andere plekken is het te warm.", "Maar op de Reiteralm ligt sneeuw!", "Drie wedstrijden in één week, en twee keer wint Oostenrijk!"]),
 ('11', "Und heute? Heute gehört die Reiteralm zu vier Bergen, die zusammenhängen: Reiteralm, Hochwurzen, Planai, und Hauser Kaibling!", ["En vandaag?", "Vandaag hoort de Reiteralm bij vier bergen die met elkaar verbonden zijn: Reiteralm, Hochwurzen, Planai en Hauser Kaibling!"]),
 ('12', "So, jetzt die Lifte! Von Gleiming bringt dich der Silver Jet hinauf, in ungefähr fünf Minuten. Da passen acht Leute hinein. Oder ich, mit Jause.", ["Zo, nu de liften!", "Vanuit Gleiming brengt de Silver Jet je naar boven, in ongeveer vijf minuten.", "Er passen acht mensen in.", "Of ik, met mijn boterhammen."]),
 ('13', "Drüben im Preuneggtal fährt der Preunegg Jet. Siebenhundert Meter höher steigst du aus. Und er hat eine Sitzheizung! Mein Popo ist begeistert.", ["Aan de andere kant, in het Preuneggtal, rijdt de Preunegg Jet.", "Zevenhonderd meter hoger stap je uit.", "En hij heeft stoelverwarming!", "Mijn billen zijn enthousiast."]),
 ('14', "Oben gibt es noch den Seppn Jet, und die Schoberbahn, die ist erst von zweitausendzwanzig. Und ganz hinauf fährt die Gasselhöhebahn!", ["Boven heb je nog de Sepp'n Jet, en de Schoberbahn, die is pas van 2020.", "En helemaal naar de top gaat de Gasselhöhebahn!"]),
 ('15', "Achtzehnhundertsechzig Meter! Da steht das Steirerherz, genau vor dem Dachstein. Da wird sogar mir warm ums Herz.", ["1860 meter!", "Daar staat het Steirerherz, recht voor de Dachstein.", "Daar krijg zelfs ik het warm van."]),
 ('16', "Und jetzt die Pisten! Zweiunddreißig Kilometer. Elf blau, achtzehn rot, und drei schwarz.", ["En nu de pistes!", "Tweeëndertig kilometer.", "Elf blauw, achttien rood en drie zwart."]),
 ('17', "Die Nummer eins ist die Weltcupstrecke. Hier hat auch Marcel Hirscher trainiert. Ich trainiere auch hier. Man sieht es nur nicht gleich.", ["Nummer één is de Weltcupstrecke.", "Hier trainde ook Marcel Hirscher.", "Ik train hier ook.", "Je ziet het alleen niet meteen."]),
 ('18', "Und dann gibt es vier schwarze Pisten: Black Horse, Black Power, Black Queen, und Black Rose. Zusammen sind sie das Black Quartett. Klingt wie eine Rockband, gell?", ["En dan zijn er vier zwarte pistes: Black Horse, Black Power, Black Queen en Black Rose.", "Samen zijn ze het Black Quartett.", "Klinkt als een rockband, hè?"]),
 ('19', "Die Black Rose ist die steilste, bis zu achtzig Prozent. Also gut. Ich fahre jetzt. Gleich. Nach dem Essen!", ["De Black Rose is de steilste, tot tachtig procent.", "Goed dan.", "Ik vertrek nu.", "Zo meteen.", "Na het eten!"]),
 ('20', "Sechzehn Hütten gibt es hier im Winter! In der Gasselhöh Hütte kommt der Apfelstrudel frisch aus dem Ofen. Ein kleines Stück geht immer.", ["Zestien hutten zijn er hier in de winter!", "In de Gasselhöh Hütte komt de apfelstrudel vers uit de oven.", "Een klein stukje kan altijd."]),
 ('21', "Bei der Steireralm gibt es Kaiserschmarrn. Auch nur ein kleiner.", ["Bij de Steireralm is er Kaiserschmarrn.", "Ook maar een kleintje."]),
 ('22', "Die Eiskarhütte hat neunzehnhunderteinundsiebzig mit nur drei Tischen angefangen. Heute hätte ich allein drei Tische gebraucht!", ["De Eiskarhütte begon in 1971 met maar drie tafels.", "Vandaag had ik er in mijn eentje drie nodig!"]),
 ('23', "Und beim Bankwirt gibt es Schaumrollen, seit neunzehnhundertneunundvierzig! Jetzt bin ich selber eine Schaumrolle.", ["En bij de Bankwirt zijn er Schaumrollen, roomhoorntjes, al sinds 1949!", "Nu ben ik zelf een roomhoorntje."]),
 ('24', "Jetzt gibt es keine Ausrede mehr. Black Rose, ich komme! Oh. Das ist aber steil.", ["Nu heb ik geen smoesjes meer.", "Black Rose, ik kom eraan!", "Oh.", "Dat is wel steil."]),
 ('25', "Schau, es geht! Ich bin der Hirscher! Ich bin, oh, oh, ohhh!", ["Kijk, het lukt!", "Ik ben Hirscher!", "Ik ben, oh, oh, ohhh!"]),
 ('26', "Ich bin sie gefahren! Na ja. Gerollt! Aber schneller war noch keiner.", ["Ik heb hem geskied!", "Nou ja.", "Gerold!", "Maar sneller was nog niemand."]),
 ('27', "Das ist die Reiteralm: angefangen mit zweiundneunzig Leuten, und einem Sessellift für zwei. Und den gibt es heute noch!", ["Dat is de Reiteralm: begonnen met 92 mensen en een stoeltjeslift voor twee.", "En die is er vandaag nog steeds!"]),
 ('28', "Und du? Nimmst du die Black Rose, oder den Apfelstrudel? Schreib es mir! Ich nehme beides. Pfiat enk, und Tschüss!", ["En jij?", "Neem jij de Black Rose of de apfelstrudel?", "Schrijf het me!", "Ik neem allebei.", "Het ga jullie goed, en tschüss!"]),
]
for n, d, nl in Z:
    w = d.split(); k = 1 + sum(1 for x in w[:-1] if x[-1] in '.!?')
    assert k == len(nl), (n, k, len(nl))
SPLITS = {'12': 2, '13': 2}                    # deze opnames lopen over twee scènes: na zoveel zinnen knippen (12 wordt 12a en 12b)
uit = []
for n, d, nl in Z:
    if n in SPLITS:
        w, s = d.split(), 0
        for i, x in enumerate(w):
            s += x[-1] in '.!?'
            if s == SPLITS[n]:
                break
        uit += [(n + 'a', ' '.join(w[:i + 1]), nl[:s]), (n + 'b', ' '.join(w[i + 1:]), nl[s:])]
    else:
        uit.append((n, d, nl))
json.dump([dict(id=n, de=d) for n, d, _ in Z], open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'opname.json'), 'w'), indent=1, ensure_ascii=False)
Z = uit
json.dump([dict(id=n, wie='onkel', de=d, nl=nl) for n, d, nl in Z], open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'zinnen.json'), 'w'), indent=1, ensure_ascii=False)
print(len(Z), 'zinnen,', sum(len(d.split()) for _, d, _ in Z), 'woorden')

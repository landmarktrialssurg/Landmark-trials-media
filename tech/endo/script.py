"""Technologies in Surgery #2: Flexible endoscopy. ~5 min. Facts checked 26 Dec 2026:
Bozzini Lichtleiter 1806 (Frankfurt; candle + mirrors; 25-page booklet, little influence); Desormeaux coined 'endoscope' 1853;
Kussmaul 1868 sword-swallower, rigid tube, poor light; Leiter & Mikulicz electric light (1880s); Schindler & Wolf semiflexible 1932,
Schindler founded American Gastroscopic Club (1941), forerunner of ASGE; Hopkins & Kapany 1954 fibre bundles; Hirschowitz, Peters,
Curtiss (Michigan): Curtiss glass-coated fibre late 1956, Feb 1957 Hirschowitz passed prototype down his own throat, demonstrated
May 1957 (American Gastroscopic Society), read a telephone directory through it; first ACMI production model Oct 1960.
Capsule: Iddan et al., Nature 2000. POEM: Inoue et al., Endoscopy 2010."""
TITLE = "Flexible Endoscopy"
C = []; S = []
def ch(num, title, sub, beats):
    C.append(title); S.append(dict(kind="sting", num=num, title=title, sub=sub, beats=beats, chapter=len(C)))
def sc(kind, beats, **kw):
    kw.update(kind=kind, beats=beats, chapter=len(C)); S.append(kw)

sc("hook", [
 ("[fast] Every day, a camera on a flexible tube travels through the mouth, down the oesophagus, and into the stomach.", "A camera on a *flexible* tube"),
 ("No incision. Often, no general anaesthetic.", "No *incision*"),
 ("[slow] Two hundred years ago, the inside of a living body was simply dark.", "The body was *dark*"),
 ("This is the story of the flexible endoscope: who started it, how it works, and what it lets us do today.", "Who · how · *today*"),
])
ch(1, "Candlelight", "Frankfurt, 1806", [("[fast] Chapter one. Seeing by candlelight.", "Chapter one")])
sc("cards", [
 ("In eighteen-oh-six, Philipp Bozzini, a doctor in Frankfurt, built the Lichtleiter: the light conductor.", "Bozzini's *Lichtleiter*, 1806"),
 ("A candle, a mirror, and a set of specula to look into the body's openings.", "Candle · mirror · *speculum*"),
 ("His short booklet had little influence at the time. But the idea was born: bring light inside, and look.", "Bring *light* inside"),
], title="The light conductor", sub="Philipp Bozzini, 1773–1809",
   chips=[(0, "Frankfurt, 1806"), (1, "Candle and mirrors"), (1, "Specula for body openings"), (2, "Little influence, at first")], art="candle")
sc("cards", [
 ("In eighteen fifty-three, the Frenchman Antonin dez-or-MOH used a brighter lamp to look into the bladder and urethra.", "*Désormeaux*, 1853"),
 ("He gave the instrument its name: the endoscope.", "He named the *endoscope*"),
], title="A name for it", sub="Antonin Jean Désormeaux, Paris",
   chips=[(0, "Brighter lamp, a straight tube"), (0, "Bladder and urethra"), (1, "Coined 'endoscope'")], art="lamp")
ch(2, "The straight tube", "Rigid scopes", [("[fast] Chapter two. Swallowing a sword.", "Chapter two")])
sc("cards", [
 ("In eighteen sixty-eight, the German physician Adolf Kussmaul watched a sword swallower and had an idea.", "Adolf *Kussmaul*, 1868"),
 ("He passed a straight metal tube into the man's stomach.", "A straight *metal* tube"),
 ("[slow] It reached the stomach. But with only a lamp at the top, he could see almost nothing.", "He saw almost *nothing*"),
], title="The sword swallower", sub="Freiburg, 1868",
   chips=[(0, "Inspired by a sword swallower"), (1, "Rigid tube, mouth to stomach"), (2, "Too little light"), (2, "Risk of perforation")], art="sword")
sc("cards", [
 ("Electric light changed that. In the eighteen-eighties, Joseph Leiter and Johann von Mikulicz put small bulbs on rigid scopes.", "*Electric* light"),
 ("Then, in nineteen thirty-two, Rudolf Schindler and the instrument maker Georg Wolf built a semi-flexible gastroscope.", "*Schindler* and *Wolf*, 1932"),
 ("Its lower part could bend, with lenses inside to carry the image around the curve.", "A tip that *bends*"),
 ("Schindler trained hundreds of doctors, and founded the society that became the A S G E. He is called the father of gastroscopy.", "Father of *gastroscopy*"),
], title="A scope that bends", sub="Rudolf Schindler and Georg Wolf, 1932",
   chips=[(0, "1880s: electric light"), (1, "1932: semi-flexible"), (2, "Lenses in a bending tip"), (3, "Founded the forerunner of ASGE")], art="schindler")
ch(3, "Light that bends", "Fibre optics, 1957", [("[fast] Chapter three. Light that bends.", "Chapter three")])
sc("fibre", [
 ("A glass fibre traps light inside it. The light hits the wall at a shallow angle and reflects, again and again, even around a curve.", "Total internal *reflection*"),
 ("A coat of lower-refractive glass keeps it from leaking.", "A *cladding* keeps light in"),
 ("In nineteen fifty-four, Harold Hopkins and Narinder Kapany in London showed that a bundle of aligned fibres could carry a picture.", "*Hopkins* and *Kapany*, 1954"),
 ("[slow] Each fibre carries one dot of the image. Keep the fibres in the same order at both ends, and the picture arrives whole.", "Each fibre = *one* dot"),
])
sc("hirsch", [
 ("At the University of Michigan, gastroenterologist Basil Hirschowitz read their paper.", "Basil *Hirschowitz*"),
 ("With physicist Wilbur Peters and his student Larry Curtiss, he drew glass fibres by hand. In late nineteen fifty-six, Curtiss made the coated fibre that worked.", "Peters and *Curtiss*"),
 ("[big] In February nineteen fifty-seven, Hirschowitz passed the prototype down his own throat. Days later, a patient's.", "Down his *own* throat"),
 ("At a meeting that May, he showed it off by reading a telephone directory through it.", "Reading a *phone book*"),
])
sc("date", [
 ("[big] In October nineteen sixty, the first production fibrescope, made with A C M I, arrived.", "*October 1960*"),
 ("The flexible endoscope had left the laboratory.", "Into *clinics*"),
], day="1960", month="OCTOBER", place="First production fibrescope (ACMI)", cite="Hirschowitz BI, et al. Gastroenterology 1958;35:50–53",
   cite2="Demonstration of a new gastroscope, the 'fiberscope'", stamp="FIRST PRODUCTION MODEL")
ch(4, "How it works", "Inside the tip", [("[fast] Chapter four. What is inside the tube.", "Chapter four")])
sc("tip", [
 ("Look at the tip of a modern gastroscope. Light guides bring light in.", "*Light* guides"),
 ("A lens, and today a tiny camera chip, captures the picture.", "Lens and *camera chip*"),
 ("A working channel lets instruments in: forceps, snares, needles, clips.", "Working *channel*"),
 ("And a nozzle washes the lens and blows air to open up the lumen.", "*Air* and *water*"),
])
sc("wheels", [
 ("Two wheels on the handle pull wires that run down the shaft.", "Wheels pull *wires*"),
 ("One bends the tip up and down, the other left and right.", "Up · down · left · *right*"),
 ("[slow] Turn both, and the tip can look back on itself, to see the cardia from inside the stomach.", "*Retroflexion*"),
])
sc("video", [
 ("In the early nineteen-eighties, a camera chip at the tip replaced the image fibres.", "*Video* endoscopy"),
 ("No more eye to the eyepiece. The whole team now watches on a screen.", "The whole team *sees*"),
 ("The fibres stayed, but only to carry light.", "Fibres carry *light* only"),
])
ch(5, "From looking to operating", "Endoscopy today", [("[fast] Chapter five. From looking, to operating.", "Chapter five")])
sc("today", [
 ("Endoscopists now remove early cancers in one piece, by submucosal dissection.", "*ESD*: cancer out in one piece"),
 ("Ultrasound on the tip stages tumours and drains collections.", "*EUS*: stage and drain"),
 ("Since two thousand, a camera in a swallowed capsule can film the small bowel.", "*Capsule*, 2000"),
 ("And per-oral endoscopic myotomy, first reported in twenty ten, cuts the muscle of achalasia from inside.", "*POEM*, 2010"),
], items=["ESD", "EUS", "Capsule", "POEM"])
sc("timeline", [
 ("Two hundred years: candle, straight tube, bending tip, glass fibres, camera chip.", "Two hundred *years*"),
 ("From a dark tube to a camera that can operate.", "From looking to *operating*"),
], events=[("1806", "Bozzini: candle"), ("1868", "Kussmaul: rigid tube"), ("1932", "Schindler: semi-flexible"), ("1957", "Hirschowitz: fibres"), ("1980s", "Video chip"), ("2000s", "Capsule · ESD · POEM")])
sc("summary", [
 ("Bozzini brought light inside. Kussmaul reached the stomach. Schindler made it bend.", "Light · reach · *bend*"),
 ("Hirschowitz made it flexible, with glass that carries light around corners.", "Glass that *bends* light"),
 ("Subscribe for more on the technologies behind modern surgery.", "Subscribe"),
], points=["1806: Bozzini's Lichtleiter, candlelight", "1868: Kussmaul, a rigid tube", "1932: Schindler and Wolf, semi-flexible",
           "1957: Hirschowitz, the fibrescope", "Tip: light, lens, channel, air and water", "1980s: video chip; now ESD, EUS, capsule, POEM"])

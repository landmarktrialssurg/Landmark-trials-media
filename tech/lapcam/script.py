"""Technologies in Surgery #4: The laparoscopic camera. ~5 min. Facts checked 2 Jan 2027:
Kelling 1901 'celioscopy' in a dog, Nitze cystoscope through abdominal wall, air insufflation (BJS 2023; Hargest 2021).
Jacobaeus 1910: 17 laparoscopies with pneumoperitoneum + 2 thoracoscopies; coined 'laparothorakoskopie' (JSLS PMC3016007).
Kalk 1929 forward-viewing scope. Hopkins rod-lens patent 1959; long glass rods, small air gaps; with double anti-reflective coating
light transmission x80 (BAUS). Storz cold light source 1960 (light outside the body, carried by glass fibres). Berci introduced
Hopkins to Storz 1965; rod-lens cystoscope 1967. Semm (gynaecology, Kiel): first laparoscopic appendectomy 13 Sept 1980 (Frontiers
2021); publications rejected. CCD: Boyle & Smith, Bell Labs (Bell Syst Tech J 1970). First solid-state chip camera for laparoscopy
1982 (AORN, Berci); Berci: video beats the monocular eyepiece, magnifies, can be recorded. Circon endoscope video camera patent
granted July 1986. After 1986 video chip: laparoscopy integrated into general surgery (JLAST 1997). Mühe 12 Sept 1985 Galloscope
(direct vision), Veress needle; presented April 1986 German Surgical Society, ridiculed; 97 by March 1987; award 1992. Mouret
17 March 1987 Lyon, video laparoscopy; ~15 in 1987; never published, showed video tape. Then Dubois (Paris), Perissat (Bordeaux)."""
TITLE = "The Laparoscopic Camera"
C = []; S = []
def ch(num, title, sub, beats):
    C.append(title); S.append(dict(kind="sting", num=num, title=title, sub=sub, beats=beats, chapter=len(C)))
def sc(kind, beats, **kw):
    kw.update(kind=kind, beats=beats, chapter=len(C)); S.append(kw)

sc("hook", [
 ("[fast] A gallbladder comes out through holes smaller than a fingertip. And the surgeon never looks at the patient.", "Never looks at the *patient*"),
 ("Every eye in the room is on a screen: the surgeon, the assistant, the nurse, the trainee.", "Every eye on the *screen*"),
 ("[slow] Forty years ago, only one person could see inside: the one with an eye pressed to the scope.", "Once: *one eye*"),
 ("This is the story of the laparoscopic camera: who started it, how it works, and where it is going.", "Who · how · *next*"),
])
ch(1, "Looking in", "1901 to 1929", [("[fast] Chapter one. A lamp inside the belly.", "Chapter one")])
sc("cards", [
 ("In nineteen-oh-one, the German surgeon Georg Kelling pushed a cystoscope, built for the bladder, through the abdominal wall of a dog.", "Georg *Kelling*, 1901"),
 ("He filled the abdomen with air first, to make room. He called it celioscopy.", "Air first: *celioscopy*"),
 ("[slow] The light came from a tiny hot bulb at the tip. The view was small and dim.", "A hot bulb at the *tip*"),
], title="The first look", sub="Georg Kelling, Dresden",
   chips=[(0, "1901: a dog"), (0, "A cystoscope through the wall"), (1, "Air to make room"), (2, "Hot bulb, dim view")], art="kelling")
sc("cards", [
 ("In nineteen-ten, the Swedish physician Hans Christian Jacobaeus reported seventeen laparoscopies in patients, and gave the method its name.", "Hans Christian *Jacobaeus*"),
 ("In nineteen twenty-nine, Heinz Kalk built a better, forward-viewing laparoscope.", "Heinz *Kalk*, 1929"),
 ("[slow] For decades it stayed a diagnostic tool: look, biopsy, and leave.", "Look, biopsy, *leave*"),
], title="Into patients", sub="Stockholm, 1910",
   chips=[(0, "1910: 17 laparoscopies"), (0, "Named laparoscopy"), (1, "1929: forward-viewing"), (2, "Diagnosis only")], art="jacob")
ch(2, "Light and lenses", "1959 to 1980", [("[fast] Chapter two. Glass rods, and cold light.", "Chapter two")])
sc("rodlens", [
 ("Old scopes were a tube of thin glass lenses, with long air gaps between them. Light was lost at every surface.", "Thin lenses, long *air gaps*"),
 ("In nineteen fifty-nine, the British physicist Harold Hopkins patented the opposite: long rods of glass, with thin gaps of air.", "Harold *Hopkins*, 1959"),
 ("[slow] Glass carries light better than air. With new coatings, the rod lens let through about eighty times more light.", "About *80 times* the light"),
])
sc("coldlight", [
 ("In nineteen sixty, the German instrument maker Karl Storz moved the lamp out of the body.", "Karl *Storz*, 1960"),
 ("A bright lamp in a box, its light carried to the tip through a cable of glass fibres. Cold light: no hot bulb inside.", "*Cold* light"),
 ("In nineteen sixty-five, the surgeon George Berci introduced Hopkins to Storz. Their rod-lens scopes changed endoscopy.", "Berci brings them *together*"),
])
sc("cards", [
 ("In Kiel, the gynaecologist Kurt Semm built an automatic insufflator, to keep the abdomen filled with carbon dioxide at a safe pressure.", "Kurt *Semm*, Kiel"),
 ("On the thirteenth of September nineteen eighty, he removed an appendix through the laparoscope.", "13 September *1980*"),
 ("[slow] Journals rejected his reports. Surgeons called it nonsense.", "Called *nonsense*"),
], title="From looking to operating", sub="Kurt Semm, gynaecologist",
   chips=[(0, "Automatic CO2 insufflator"), (1, "1980: appendix removed"), (2, "Reports rejected")], art="semm")
ch(3, "The chip", "1970 to 1986", [("[fast] Chapter three. A camera on the scope.", "Chapter three")])
sc("ccd", [
 ("At Bell Labs, Willard Boyle and George Smith invented the charge-coupled device: a silicon chip that turns light into electric charge.", "The *CCD* chip"),
 ("Each tiny square collects light, builds up charge, and passes it along, row by row, to be read out as an image.", "Light to *charge* to image"),
 ("Better cameras split the light with a prism into red, green and blue, one chip for each colour: the three-chip camera.", "*Three* chips: red, green, blue"),
])
sc("tower", [
 ("In the early nineteen-eighties, chip cameras became small enough to clip onto the eyepiece of a laparoscope.", "Clip it on the *eyepiece*"),
 ("The camera head sends the signal to a control unit, and the picture goes up on a monitor.", "Camera · unit · *monitor*"),
 ("[slow] George Berci listed the gains: both eyes on a big screen, not one at a peephole. A magnified view. And a recording.", "Both eyes · *magnified* · recorded"),
 ("Now the assistant could see, and hold the camera, and the surgeon had both hands free.", "Two hands *free*"),
])
ch(4, "Gallbladder revolution", "1985 to 1990", [("[fast] Chapter four. The operation that changed everything.", "Chapter four")])
sc("date", [
 ("[big] On the twelfth of September nineteen eighty-five, in Böblingen, Germany, Erich Mühe removed a gallbladder through his own scope, the Galloscope.", "*12 September 1985*"),
 ("He looked straight through it, without video. When he presented his cases in nineteen eighty-six, surgeons ridiculed him.", "Direct view · *ridiculed*"),
], day="1985", month="12 SEPTEMBER", place="Erich Mühe, Böblingen", cite="The Galloscope: direct vision, no camera",
   cite2="German Surgical Society: rejected in 1986, honoured in 1992", stamp="FIRST LAP CHOLE")
sc("date", [
 ("[big] On the seventeenth of March nineteen eighty-seven, in Lyon, Philippe Mouret removed a gallbladder watching a video screen.", "*17 March 1987*"),
 ("He never published it. But his video spread to Paris and Bordeaux, and within a few years, laparoscopic cholecystectomy was everywhere.", "The video *spread*"),
], day="1987", month="17 MARCH", place="Philippe Mouret, Lyon", cite="Video laparoscopy: the whole team could see",
   cite2="Then Dubois in Paris, Perissat in Bordeaux", stamp="ON THE SCREEN")
ch(5, "Sharper and deeper", "The camera today", [("[fast] Chapter five. Seeing more than the eye.", "Chapter five")])
sc("today", [
 ("High definition brought fine detail: small vessels, nerves and planes.", "*High* definition"),
 ("Three-dimensional cameras gave back depth, with two lenses and glasses.", "*3D*: depth again"),
 ("Four K and larger screens sharpened it further.", "*4K*"),
 ("[slow] And near-infrared cameras now see what the eye cannot: dye glowing in bile ducts, blood flow, and lymph nodes.", "See the *invisible*"),
], items=["High definition", "3D", "4K", "Near-infrared"])
sc("uses", [
 ("Chips now sit at the tip of flexible scopes, inside robotic arms, and in the laparoscope itself.", "Chip at the *tip*"),
 ("[slow] But the camera is also the assistant's job: keep the horizon level, the target centred, and the lens clean.", "Level · centred · *clean*"),
])
sc("timeline", [
 ("From a hot bulb inside a dog, to a screen the whole team can share.", "From a bulb to a *screen*"),
], events=[("1901", "Kelling: celioscopy"), ("1910", "Jacobaeus: patients"), ("1959", "Hopkins rod lens"), ("1960", "Storz cold light"),
           ("1980", "Semm: appendix"), ("1982", "Chip camera"), ("1985", "Mühe: gallbladder"), ("1987", "Mouret: on video")])
sc("summary", [
 ("Kelling looked in. Hopkins and Storz brought the light. The chip camera put the view on a screen.", "Look · light · *screen*"),
 ("And when the whole team could see, keyhole surgery took over.", "The team could *see*"),
 ("Subscribe for more on the technologies behind modern surgery.", "Subscribe"),
], points=["1901: Kelling, celioscopy in a dog", "1910: Jacobaeus, 17 patients", "1959–1965: Hopkins rod lens, Storz cold light",
           "1980: Semm, laparoscopic appendix", "1980s: chip camera on the eyepiece", "1985 Mühe, 1987 Mouret: the gallbladder"])

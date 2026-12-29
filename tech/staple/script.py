"""Technologies in Surgery #3: Surgical staplers. ~5 min. Facts checked 29 Dec 2026:
Hültl (1868-1940, Budapest) + Victor Fischer: first used May 1908; heavy (sources 3.6-5 kg), ~2 h to assemble/load with tweezers;
1909: 21 successful procedures; ~50 built. Aladár Petz: lighter (~1 kg) gastric stapler, nickel-silver clips, presented 1921
(8th Congress of Hungarian Surgeons). USSR: NIIEKhAI founded Sept 1951 (Moscow); first device Gudov's vascular stapler (tantalum
staples); family incl. bronchus (UKB-25), gastric; staples loaded one by one. Ravitch: 1958 NRC delegation, Kiev, Amosov demonstrated
staplers in lung surgery; brought instruments home; lab work late 1958 with Steichen. Leon Hirsch (dry-cleaning equipment) founded
USSC 1964; disposable pre-sterilised cartridges; design on market 1967 (Auto Suture). Ethicon entered 1977. Knight & Griffen,
Surgery 1980: double stapling (TA linear + EEA circular). Staples B-shaped: small vessels pass through (Time 1960s: "Blood through Bs")."""
TITLE = "Surgical Staplers"
C = []; S = []
def ch(num, title, sub, beats):
    C.append(title); S.append(dict(kind="sting", num=num, title=title, sub=sub, beats=beats, chapter=len(C)))
def sc(kind, beats, **kw):
    kw.update(kind=kind, beats=beats, chapter=len(C)); S.append(kw)

sc("hook", [
 ("[fast] Close the jaws. Squeeze. In a few seconds, rows of tiny metal staples seal the bowel, and a blade cuts between them.", "Close · squeeze · *seal*"),
 ("Two sealed ends, no needle, no knot.", "No needle, no *knot*"),
 ("[slow] A century ago, the first machine to do this weighed kilograms, and took about two hours to load.", "Once: *two hours* to load"),
 ("This is the story of the surgical stapler: who started it, how it works, and what it lets us do today.", "Who · how · *today*"),
])
ch(1, "Budapest", "1908 to 1921", [("[fast] Chapter one. A sewing machine for the stomach.", "Chapter one")])
sc("cards", [
 ("In May nineteen-oh-eight, the Budapest surgeon Hümér Hültl used a new machine to close the stomach.", "Hümér *Hültl*, 1908"),
 ("He designed it with Victor Fischer, a maker of surgical instruments. It laid down rows of fine wire staples.", "With Victor *Fischer*"),
 ("[slow] It was heavy, and took about two hours to assemble and load, staple by staple, with tweezers.", "Two hours to *load*"),
 ("Hültl reported twenty-one successful operations in nineteen-oh-nine. Only about fifty machines were ever built.", "Only about *50* built"),
], title="The first stapler", sub="Hümér Hültl and Victor Fischer, Budapest",
   chips=[(0, "First used May 1908"), (1, "Rows of wire staples"), (2, "Heavy, ~2 hours to load"), (3, "21 successes reported, 1909")], art="hultl")
sc("cards", [
 ("In nineteen twenty-one, Aladár Petz, another Budapest surgeon, showed a far lighter version at the Congress of Hungarian Surgeons.", "Aladár *Petz*, 1921"),
 ("About one kilogram, with clips of nickel and silver.", "About *one* kilogram"),
 ("The Petz clamp was used to close the stomach in gastric resections for decades.", "The *Petz* clamp"),
], title="Lighter", sub="Aladár Petz, Budapest",
   chips=[(0, "Shown in 1921"), (1, "About 1 kg"), (1, "Nickel-silver clips"), (2, "Gastric resections for decades")], art="petz")
ch(2, "Across the Iron Curtain", "1951 to 1967", [("[fast] Chapter two. From the Soviet Union to the world.", "Chapter two")])
sc("cards", [
 ("In September nineteen fifty-one, the Soviet Union founded a research institute in Moscow just for surgical instruments.", "Moscow, *1951*"),
 ("Its first success was Gudov's stapler, joining blood vessels with tantalum staples.", "*Vascular* stapler"),
 ("A whole family followed: for the bronchus, the lung, the stomach and the bowel.", "Bronchus · lung · *stomach*"),
 ("[slow] But every staple still had to be loaded by hand.", "Still loaded *by hand*"),
], title="An institute for staplers", sub="Moscow, 1951",
   chips=[(0, "Founded September 1951"), (1, "Gudov: tantalum staples"), (2, "A family of staplers"), (3, "Loaded one by one")], art="soviet")
sc("ravitch", [
 ("In nineteen fifty-eight, the American surgeon Mark Ravitch visited the Soviet Union with a medical delegation.", "Mark *Ravitch*, 1958"),
 ("In Kiev, Nikolai Amosov showed him staplers closing the bronchus in lung surgery.", "Kiev: *Amosov*"),
 ("Ravitch brought instruments home to Baltimore, and tested them with Félicien Steichen.", "With Félicien *Steichen*"),
 ("Then he showed one to Leon Hirsch, who ran a small dry-cleaning equipment business.", "Enter Leon *Hirsch*"),
])
sc("date", [
 ("[big] In nineteen sixty-four, Hirsch founded the United States Surgical Corporation.", "*1964*"),
 ("Its big idea: staples pre-loaded in a sterile, disposable cartridge. No tweezers. Its first stapler reached the market in nineteen sixty-seven.", "The *cartridge*"),
], day="1964", month="UNITED STATES", place="United States Surgical Corporation", cite="Disposable, pre-loaded staple cartridges",
   cite2="First American stapler on the market, 1967", stamp="NO MORE TWEEZERS")
ch(3, "How it works", "Inside the jaws", [("[fast] Chapter three. What happens inside the jaws.", "Chapter three")])
sc("staple", [
 ("A staple starts as an open U, sitting in the cartridge.", "An open *U*"),
 ("Fire, and a sled pushes drivers up. The legs pass through the tissue and hit pockets in the anvil.", "Sled · driver · *anvil*"),
 ("The pockets curl each leg back on itself. The staple closes into a B.", "It closes into a *B*"),
 ("[slow] The B is the trick. It holds the tissue firmly, but leaves room for small vessels, so blood still reaches the edge.", "Room for *blood*"),
])
sc("rows", [
 ("Staples lie in staggered rows, so every gap in one row is covered by the next.", "*Staggered* rows"),
 ("In a linear cutter, a blade runs between the rows. One firing: both ends sealed, and divided.", "Seal and *divide*"),
 ("Cartridges come in different staple heights, colour-coded, chosen to match the thickness of the tissue.", "Height matches *thickness*"),
 ("Squeeze the tissue for a few seconds before firing, and the staples form better.", "Compress, *then* fire"),
])
sc("circular", [
 ("The circular stapler joins two tubes end to end. The anvil goes into the upper bowel, the shaft up through the anus.", "*Circular* stapler"),
 ("Close, fire: two rings of staples, and a circular knife cuts out the centre.", "Two rings, one *knife*"),
 ("Check the two rings of tissue, the doughnuts. Both complete means a complete join.", "Check the *doughnuts*"),
 ("In nineteen eighty, Knight and Griffen closed the rectum with a linear stapler first, then fired the circular stapler across it: the double-stapling technique.", "*Double* stapling, 1980"),
])
ch(4, "Smaller and smarter", "Staplers today", [("[fast] Chapter four. Smaller, and smarter.", "Chapter four")])
sc("today", [
 ("In the nineteen-nineties, staplers shrank to pass through twelve-millimetre ports for laparoscopic surgery.", "Through a *12 mm* port"),
 ("Their jaws learned to bend, to reach deep into the pelvis and the chest.", "Jaws that *bend*"),
 ("Now a motor can do the firing, keeping the tip still.", "*Powered* firing"),
 ("And some measure the tissue as they fire, and adjust.", "*Smart* staplers"),
], items=["Laparoscopic", "Articulating", "Powered", "Smart"])
sc("uses", [
 ("Today they divide the stomach in a sleeve gastrectomy, the lung in a lobectomy, and the bowel in almost every resection.", "Sleeve · lung · *bowel*"),
 ("They join oesophagus to stomach, and colon to rectum, deep in the pelvis.", "Joins in the *pelvis*"),
 ("[slow] But a stapler is only as good as its choice: the right height, the right tissue, the right blood supply.", "Choose *well*"),
])
sc("timeline", [
 ("A century: from a machine loaded with tweezers to a motor that senses tissue.", "*A century*"),
 ("Budapest, Moscow, Baltimore, and every operating theatre today.", "From Budapest to *today*"),
], events=[("1908", "Hültl and Fischer"), ("1921", "Petz clamp"), ("1951", "Moscow institute"), ("1958", "Ravitch in Kiev"), ("1964", "Cartridges: USSC"), ("1980", "Double stapling"), ("1990s+", "Laparoscopic, powered")])
sc("summary", [
 ("Hültl built the first stapler. Petz made it light. Moscow made a family. Ravitch and Hirsch made it disposable.", "Build · lighten · *spread*"),
 ("A B-shaped staple, staggered rows, a blade between: sealed, divided and still perfused.", "The *B* keeps blood flowing"),
 ("Subscribe for more on the technologies behind modern surgery.", "Subscribe"),
], points=["1908: Hültl and Fischer, Budapest", "1921: Petz, a lighter clamp", "1951: Moscow's stapler institute",
           "1958–1964: Ravitch, Steichen, Hirsch; cartridges", "B-shaped staples in staggered rows; blade between", "1980 double stapling; 1990s laparoscopic; now powered"])

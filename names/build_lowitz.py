"""Lowitz orientation and alternate Lowitz ("Tricker") orientation, with interim names for alternate Parry orientation.
From the naming options in Marko's nomenclature paper and his list of the 120° arcs (24 Dec 2026). Positions from lowitz_geometry.py (lowitz_facts.json).
Names are templates; the slots {F22} etc. are filled from the reader's options."""
import sys, json, itertools
sys.path.insert(0, "/home/claude/names")
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from hierarchy_text import STATUS

ME, CL = "Marko Riikonen", "Claude (for Marko to judge)"
OK = "Claude, accepted by Marko"
B9, N9 = Font(name="Arial", size=9, bold=True), Font(name="Arial", size=9)
WRAP = Alignment(wrap_text=True, vertical="top")
GREY, BLUE = PatternFill("solid", fgColor="F2F2F2"), PatternFill("solid", fgColor="DDEBF7")
OUT = "/home/claude/names/halo_names_lowitz.xlsx"
J = json.load(open("/home/claude/names/lowitz_facts.json")); FACT, VF = J["arcs"], J["altparry"]

# ---------------------------------------------------------------- options (index 0 = default)
FAM = [("Lowitz", "Lowitz arc", "flip-Lowitz arc", "120° Lowitz arc", "120° flip-Lowitz arc"),
       ("parhelic", "parhelic arc", "flip-parhelic arc", "120° parhelic arc", "120° flip-parhelic arc"),
       ("22° contact", "22° contact arc", "flip-parhelic arc", "120° parhelic arc", "120° flip-parhelic arc")]
FLIP = [("as the family word", None), ("Liljequist", "Liljequist arc"), ("Schulthess", "Schulthess arc"), ("reflected Lowitz", "reflected Lowitz arc")]
W46 = [("46° contact", "46° contact arc"), ("46° Lowitz", "46° Lowitz arc"), ("46° parhelic", "46° parhelic arc")]
# name, (classic prefix on a word, on a number, orientation name), (the same for alternate)
LO, AL = "Lowitz ", "alternate Lowitz "
AX = [("alternate", ("", "", LO), ("alternate ", "alternate ", AL)), ("alternative", ("", "", LO), ("alternative ", "alternative ", "alternative Lowitz ")), ("alt", ("", "", LO), ("alt ", "alt ", "alt Lowitz ")),
      ("classic / alternate", ("classic ", "classic ", "classic Lowitz "), ("alternate ", "alternate ", AL)), ("edge / face", ("edge-", "edge-axis ", "edge-axis "), ("face-", "face-axis ", "face-axis ")),
      ("Nurminen-Laukkanen-Ji", ("", "", LO), (None, "alternate ", AL)), ("S / U", ("S ", "S ", "S "), ("U ", "U ", "U "))]
THIRD = ["dual-path", "axis-symmetric", "dual-oblique"]
MID = ["middle", "circular"]
PERP = ["perpendicular", "perp", "normal"]
WORDS = [("adj", "alt"), ("adjacent", "alternate")]
DEF = dict(fam=0, flip=0, w46=0, ax=0, third=0, mid=0, perp=0, words=0)
def fill(t, **o):
    o = {**DEF, **o}; f, a = FAM[o["fam"]], AX[o["ax"]]; w = W46[o["w46"]][1]; num = f[1][0].isdigit()
    def ax(p, word, isnum):
        if p[0] is None and not isnum: return "Nurminen-Laukkanen-Ji arc"
        return p[1 if isnum or num else 0] + word
    s = {"F22": ax(a[1], f[1], False), "G22": ax(a[2], f[1], False), "F46": ax(a[1], w, True), "G46": ax(a[2], w, True), "GLAT": a[2][1], "FLAT": a[1][1], "FO": a[1][2], "GO": a[2][2],
         "FF": FLIP[o["flip"]][1] or f[2], "F120": f[3], "FF120": f[4], "T": THIRD[o["third"]], "M": MID[o["mid"]], "P": PERP[o["perp"]],
         "adj": WORDS[o["words"]][0], "alt": WORDS[o["words"]][1]}
    for k, v in s.items(): t = t.replace("{" + k + "}", v)
    return t

# ---------------------------------------------------------------- schemes
SCH = ["Upper & lower", "Letters", "Axis faces", "Parallel & perpendicular", "Oblique faces", "Parry-related", "Orientation-raypath"]
HDR = ["Lowitz - upper,lower,middle", "Lowitz - ABC", "Lowitz - axis faces", "Lowitz - parallel,perpendicular", "Lowitz - oblique faces", "Lowitz - Parry-related", "Lowitz - orientation,raypath"]
FALL = " The families that have no word of their own in this scheme take the letters."
TXT = [
 ("The current names: upper (35), lower (46) and middle or circular (57) Lowitz arc, after the side where they touch the 22° halo when the light is above the horizon. In the alternate family the same rule gives the opposite: 35 is the lower, 46 the upper and 57 the middle one. Of the alternate 46° arcs, two are replicas of the 46° supralateral and infralateral arcs and take those names." + FALL,
  "The names in use, and they can be read off the sky.", "Upper and lower change places when the light is below the horizon. The 46° contact arcs have no such words.", "1", ME),
 ("Letters in the order of the raypaths: A = 35, B = 46, C = 57. In the 120° arcs one letter covers all raypaths that draw the same arc, and the prism-face raypath gives it: A = 3568, B = 4673, C = 5784. In the 46° arcs A is dual-path, B basal-prism, C prism-basal. In the alternate orientation B and C are the same raypaths, but A splits into two halos, A1 (13) and A2 (31).",
  "Short, works for every family, and a letter means the same raypath in both orientations.", "Letters to learn.", "2", ME),
 ("Which face lies on the spin axis: the light goes in through it (axis-entry), out through it (axis-exit), or through neither (dual-path). On the axis means parallel to it in the classic orientation and cut by it in the alternate one. The 46° arcs: dual-path, basal-prism and prism-basal; in the alternate orientation also by the axis face, basal-axis and axis-basal, against basal-oblique and oblique-basal.",
  "One set of words for both orientations.", "\"Axis\" stands for two different things, parallel to the axis and at right angles to it.", "3", ME),
 ("As Axis faces, but saying how the face lies: entry-parallel and exit-parallel in the classic orientation, entry-perpendicular and exit-perpendicular in the alternate one." + FALL,
  "Exact, and the word alone tells the orientation.", "Long, and parallel to what has to be explained.", "4", ME),
 ("Named after the faces that are oblique to the spin axis: exit-oblique (35), entry-oblique (46), dual-oblique (57)." + FALL,
  "The same three words hold in both orientations without a change of meaning.", "35, which enters through the axis face, is named after its exit.", "5", ME),
 ("Named after the Parry arc that the arc turns into when the crystal stands in Parry position: shallowcave (35), deepcave (46), vex (57). For the alternate orientation the alternate Parry arcs give vexcave (35), vex (46) and deepcave (57)." + FALL,
  "Ties the Lowitz arcs to the Parry arcs that they touch.", "Vex is 57 in one family and 46 in the other. The shape words fit the Parry arcs, not the Lowitz arcs themselves. Doubtful for the flip arcs: in photos 3b5 shoots past the Parry arc 35 that it should touch (Marko).", "6", ME),
 ("The orientation code and the raypath, b for a reflection from or entry through either basal face: low 35, low 3b5, low 3b568. The alternate orientation is \"alt low\".",
  "Exact, and the same form as in the other tables.", "A code rather than a name.", "the raypath column", ME),
]
# rows: code, orientation (F classic / G alternate), family key, raypath, code raypath, seven templates, what it is, status, log code, aliases
R = []
def row(code, ori, fam, ray, t, what, st=None, log=None, alias=None, blue=()): R.append(dict(code=code, ori=ori, fam=fam, ray=ray, t=t, what=what, st=st, log=log, alias=alias, blue=blue))
U3 = (["upper", "lower", "{M}"], ["axis-entry", "axis-exit", "{T}"], ["entry-parallel", "exit-parallel", "{T}"], ["exit-oblique", "entry-oblique", "dual-oblique"], ["shallowcave", "deepcave", "vex"])
G3 = (["lower", "upper", "{M}"], U3[1], ["entry-{P}", "exit-{P}", "{T}"], U3[3], ["vexcave", "vex", "deepcave"])
RAY, L3 = ["35", "46", "57"], "ABC"
def six(fam, words, k, pre=""):
    """the six name schemes for number k of a triplet"""
    n = [f"{pre}{w[k]} {{{fam}}}" for w in words]; return [n[0], f"{pre}{{{fam}}} {L3[k]}", n[1], n[2], n[3], n[4]]
for k in range(3):
    row(1100 + k, "F", "22° refraction", RAY[k], six("F22", U3, k) + ["low " + RAY[k]], "Two prism faces 60° apart.", "x", ["LOA", "LOB", "LOC"][k],
        ["upper Lowitz arc", "lower Lowitz arc", "middle Lowitz arc; circular Lowitz arc"][k])
for k in range(3):
    b = f"{RAY[k][0]}b{RAY[k][1]}"
    row(1105 + k, "F", "flip-parhelic", b, six("FF", U3, k) + ["low " + b], ["Concave. In theory tangent to the Parry arcs 35 and 64, but in photos it shoots past 35 (Marko).", "Convex. In theory tangent to the Parry arcs 46 and 53.", "Convex, with an arrowhead at the flip parhelion. Not seen in the spotlight displays with light from below the horizon, though 3b5 and 4b6 are plentiful in them (Marko)."][k] + " One reflection from a basal face; not the arc above mirrored in the horizon.", ["x", "x", None][k], ["CLA", "VLA", "SLA"][k],
        "Schulthess arcs; Liljequist arcs; reflected Lowitz arcs; subparhelic arcs (Walter Tape); " + ["concave", "convex", "sharp"][k] + " Liljequist arc")
F46 = ["dual-path", "basal-prism", "prism-basal"]
for k in range(3):
    n, lt = F46[k] + " {F46}", "{F46} " + L3[k]
    row(1110 + k, "F", "46° refraction", ["13,31", "14", "41"][k], [lt, lt, n, n, n, lt, "low " + ["13,31", "14", "41"][k]],
        ["Touches the 46° halo straight above and below the light at every light elevation, as the tangent arc does the 22° halo.", "In through a basal face, out through an oblique prism face.", "In through an oblique prism face, out through a basal face."][k],
        "x", ["46CA", "46CB", "46CC"][k], ["46° Lowitz arcs; 46° contarc A; 46° tangent arc", "46° Lowitz arcs; 46° contarc B", "46° Lowitz arcs; 46° contarc C"][k])
R120 = {("F", "adj"): (["3568,b56b", "4673,b34b", "5784,b45b"], ["3b568,bb56b", "4b673,bb34b", "5b784,bb45b"]), ("F", "alt"): (["b35b", "b46b", "b57b"], ["bb35b", "bb46b", "bb57b"]),
        ("G", "adj"): (["4673,b34b", "3568,b56b", "5784,b45b"], ["4b673,bb34b", "3b568,bb56b", "5b784,bb45b"]), ("G", "alt"): (["b46b", "b35b", "b57b"], ["bb46b", "bb35b", "bb57b"])}
W120 = {"adj": "The light is reflected from two adjacent prism faces: 5 and 6 in 3568, 3 and 4 in b34b.", "alt": "The light is reflected from two alternate prism faces."}
for ori, base in (("F", 1120), ("G", 1200)):
    for i, w in enumerate(("adj", "alt")):
        for fl in (0, 1):
            for k in range(3):
                lt = f"{{{'FLAT' if ori == 'F' else 'GLAT'}}}{{{w}}} {{{'FF120' if fl else 'F120'}}} {L3[k]}"; ry = R120[(ori, w)][fl][k]; seen = ori == "F" and w == "adj" and fl and k == 2
                row(base + 10 * fl + 5 * i + k, ori, "120° flip" if fl else "120°", ry, [lt] * 6 + [("low " if ori == "F" else "alt low ") + ry.split(",")[0]],
                    W120[w] + (" One more reflection, from a basal face." if fl else "") + (" Mostly 41875 (5b784), less 21452 (Marko's simulations)." if seen else "") + (f" Looks like the classic {'alt' if w == 'adj' else 'adj'} arc {L3[k]}." if ori == "G" else ""),
                    "x" if seen else None, "120A" if seen else None, "120° arc" if seen else None)
row(1140, "F", "point arcs", "4,7,474,375 …", ["{FO}helic arc"] * 6 + ["low like4"], "Reflection from prism face 4 (and 5, 7, 8). The edge of the light lies where these faces are at 60° from the horizontal, so it is the doppelgänger of the Parry helic arc.")
row(1141, "F", "point arcs", "1421,7147,6148 …", ["{FO}flipanthelic arc"] * 6 + ["flip low like4"], "The same with a reflection from a basal face. Doppelgänger of the Parry flipanthelic arc.")
row(1142, "F", "point arcs", "1321,3163 …", ["{FO}flip parhelic circle"] * 6 + ["low 1321"], "One reflection from a basal face and one from prism face 3 or 6: sharp at every spin angle. This orientation makes no parhelic circle.", "x", "LFPC")
for k in range(3):
    row(1150 + k, "G", "22° refraction", RAY[k], six("G22", G3, k) + ["alt low " + RAY[k]], "Two prism faces 60° apart, the spin axis through faces 3 and 6.", ["x", "x", None][k], ["NLJAA", "NLJAB", "NLJAC"][k],
        "Nurminen arcs; Nurminen-Laukkanen-Ji arcs; alternate Lowitz arcs; Lowitz arcs of type 4, 5 and 6", (0, 5))
ALT46 = [("13", "A1", "supralateral", "basal-axis", "In through a basal face, out through axis face 3. The same wedge in the same positions as in the 46° supralateral arc of column crystals: an exact replica."),
         ("31", "A2", "infralateral", "axis-basal", "In through axis face 3, out through a basal face. An exact replica of the 46° infralateral arc."),
         ("14", "B", None, "basal-oblique", "In through a basal face, out through an oblique prism face. Pink in Marko's simulation."),
         ("41", "C", None, "oblique-basal", "In through an oblique prism face, out through a basal face. White in Marko's simulation.")]
for k, (r_, lt, lat, ax, wh) in enumerate(ALT46):
    let = "{G46} " + lt; n = ax + " {G46}"
    row(1160 + k, "G", "46° refraction", r_, [f"{{GLAT}}46° {lat} arc" if lat else let, let, n, n, n, let, "alt low " + r_], wh, blue=(0, 1, 2, 3, 4, 5))
PTS = [("3,363", "parhelic circle", "alt low 3", "Reflection from the axis face, which stays vertical: sharp at every spin angle. This orientation makes no flip parhelic circle."),
       ("4,7,474 …", "30° helic arc", "alt low like4", "Reflection from the faces oblique to the spin axis. The edge of the light lies where they are 30° from the horizontal, so by the rule of the helic arcs it is a 30° helic arc."),
       ("1421,7147 …", "flipanthelic arc", "flip alt low like4", "The same with a reflection from a basal face. It does not have the course of the common flipanthelic arc.")]
for k, (ry, nm, cd, wh) in enumerate(PTS): row(1170 + k, "G", "point arcs", ry, ["{GO}" + nm] * 6 + [cd], wh, blue=(0, 1, 2, 3, 4, 5, 6))
R.sort(key=lambda x: x["code"])
FAMHEAD = {("F", "22° refraction"): "{F22}s", ("F", "flip-parhelic"): "{FF}s", ("F", "46° refraction"): "{F46}s", ("F", "point arcs"): "{FO}point arcs", ("G", "22° refraction"): "{G22}s", ("G", "46° refraction"): "{G46}s", ("G", "point arcs"): "{GO}point arcs"}
def famhead(x):
    if x["fam"].startswith("120°"): return x["t"][1][:-2] + "s"
    return FAMHEAD[(x["ori"], x["fam"])]

OPTS = [
 ("Word for the family", [("Lowitz arc", "Lowitz arc A, flip-Lowitz arc A, 120° Lowitz arc", "The name in use.", "Everybody knows it.", "Lowitz saw one of the arcs.", ME),
   ("parhelic arc", "parhelic arc A, flip-parhelic arc A, 120° parhelic arc", "From Walter Tape's subparhelic arcs: the arcs that go through the parhelia, the flip parhelia and the 120° parhelia.", "No person, one word for all three places, and it says where to look.", "Close to parhelic circle. The arcs go exactly through the parhelion only while the crystals include plate positions.", ME),
   ("22° contact arc", "22° contact arc A beside 46° contact arc A", "Tape's and Moilanen's contact arcs of Angle X: two contact points that merge, after which the arc detaches. The flip and 120° arcs have no contact points and take the parhelic words.", "No person, and the 22° and 46° arcs of one crystal get matching names.", "The tangent arc and the odd radius column arcs are contact arcs too.", CL)]),
 ("Word for the flip family", [("as the family word", "flip-Lowitz arc, flip-parhelic arc", "Follows the choice above.", "Nothing new to learn.", "They are not the Lowitz arcs mirrored in the horizon, which is what flip means elsewhere. Written with a hyphen, as in Marko's list, flip belongs to the parhelion: the arcs of the flip parhelion.", ME),
   ("Liljequist arc", "Liljequist arc A", "A person.", "Liljequist described them, as lateral tangential arcs to the 22° halo.", "The Liljequist parhelion is something else.", ME), ("Schulthess arc", "Schulthess arc A", "A person.", "The name most people use.", "Says nothing of the arc.", ME),
   ("reflected Lowitz arc", "reflected Lowitz arc A", "The older name on The Halo Vault.", "Says how it is made.", "In these tables reflection stands for light reflected from a surface.", CL)]),
 ("Word for the 46° arcs", [("46° contact arc", "46° contact arc A", "Greenler's word and the Finnish tradition.", "No person, and says how the arcs behave.", "The dual-path arc never detaches.", ME),
   ("46° Lowitz arc", "46° Lowitz arc A", "Used in Angle X.", "Ties them to the Lowitz arcs.", "Lowitz saw none of them.", ME),
   ("46° parhelic arc", "46° parhelic arc A", "Goes with parhelic arc.", "One word for the whole orientation.", "There is no 46° parhelion in plate orientation for them to go through.", ME)]),
 ("The dual-path 46° arc alone", [("no name of its own", "46° contact arc A", "", "Stays in the triplet.", "", ME), ("46° tangent arc", "46° tangent arc", "It touches the 46° halo at every light elevation, as the tangent arc the 22° halo.", "Says what the arc looks like.", "Takes it out of the triplet, and the other two have no matching name.", ME)]),
 ("Telling the two orientations apart", [("alternate", "Lowitz arc A, alternate Lowitz arc A", "The classic one has no word.", "In use.", "Alternate says nothing, and in the 120° arcs it means the prism faces.", ME), ("alternative", "alternative Lowitz arc A", "The same.", "", "Longer.", ME), ("alt", "alt Lowitz arc A, alt 46° contact arc A", "The same.", "Short.", "In the 120° arcs alt means alternate prism faces. No clash if the orientation goes by a letter.", ME),
   ("classic / alternate", "classic Lowitz arc A, alternate Lowitz arc A", "Both have a word.", "Clear when both are talked about.", "Longer names for the common arcs.", ME),
   ("edge / face", "edge-Lowitz arc A, face-Lowitz arc A, face-parhelic arc A, face-axis 46° contact arc", "The spin axis goes through edges or faces.", "Says what the difference is.", "Turned around in Parry position: the edge-axis crystal has a face on top, the face-axis crystal an edge.", ME),
   ("Nurminen-Laukkanen-Ji", "Nurminen-Laukkanen-Ji arc A, alternate 46° contact arc A", "The persons who photographed and explained them, for the 22° arcs only.", "Credit where it is due, and no Lowitz.", "Long.", ME),
   ("S / U", "S parhelic arc A, U parhelic arc A, U 46° contact arc A1", "One letter for each orientation, always in front of the family word, so that it is not read as the shape of the arc: see the tab Orientation letters.", "No person and no alternate, and alt is left for the prism faces.", "Has to be learned.", OK)]),
 ("Third arc, by raypath", [("dual-path", "dual-path Lowitz arc", "The raypath is the same both ways.", "", "", ME), ("axis-symmetric", "axis-symmetric Lowitz arc", "Both faces lie alike to the spin axis.", "", "", ME), ("dual-oblique", "dual-oblique Lowitz arc", "Both faces are oblique to the spin axis.", "Of a piece with the Oblique faces scheme.", "", ME)]),
 ("Third arc, by place", [("middle", "middle Lowitz arc", "", "Holds in both orientations.", "", ME), ("circular", "circular Lowitz arc", "", "In use.", "Does not fit the alternate one.", ME)]),
 ("Perpendicular", [("perpendicular", "entry-perpendicular", "", "", "Long.", ME), ("perp", "entry-perp", "", "Short.", "", ME), ("normal", "entry-normal", "", "Short.", "Also means usual.", ME)]),
 ("120° arcs, prism faces", [("adj / alt", "adj 120° parhelic arc A, alt 120° parhelic arc A", "The light is reflected from adjacent or alternate prism faces.", "In Marko's list, for the basal raypaths.", "", ME), ("adjacent / alternate", "adjacent 120° parhelic arc A", "The full words.", "No abbreviation.", "Longer.", ME)]),
]
LET = [("random", "O", "Round: turned any way.", ME), ("Parry", "Z", "The end of the crystal: two horizontal prism faces and a sloping one.", ME), ("alternate Parry", "N", "The end of the crystal: two vertical prism faces and a sloping one. Z turned by 90°.", ME),
       ("plate", "I", "The crystal from the side: two horizontal basal faces joined by an upright main axis.", OK), ("column", "H", "The crystal from the side: two vertical basal faces joined by a lying main axis. I turned by 90°, as the column is the plate turned by 90°.", OK),
       ("Lowitz (classic, edge-axis)", "S", "A rounded Z: the crystal that turns through the Z position.", OK), ("alternate Lowitz (Tricker, face-axis)", "U", "A rounded N: the crystal that turns through the N position.", OK), ("Moilanen", "–", "Waits for the orientation. A, E, F, K, T, V, W, X and Y are free and have clear shapes.", OK)]
SUB = [("plate", "Spin angles near the plate position (basal faces near horizontal).", "Lowitz A (plate)"), ("intermediate", "An inclined plate: neither plate nor Parry position. There are observations that clearly call for it.", "Lowitz A (intermediate)"),
       ("Parry", "Spin angles near the Parry position. In the alternate orientation: alternate Parry.", "Lowitz A (Parry)"), ("full", "All spin angles. Rules out the other three.", "Lowitz A (full)"), ("(nothing chosen)", "Not stated.", "Lowitz A")]
V = [("vex", "1", "46", "46,53", None, "Vex at every light elevation."), ("vex", "2", "86", "73,86", None, "Mirror-image partner of the one above."), ("vexcave", "1", "35", "35,64", None, "Mirror-image partner of the one below."),
     ("vexcave", "2", "37", "37,68", None, "Vex with the light below about 57°, shallowcave above."), ("deepcave", "1", "57", "48,57", None, "Deepcave. Lies beyond the zenith with the light above 68°."), ("deepcave", "2", "75", "84,75", None, "Mirror-image partner of the one above.")]
V46 = [("46° {V} parhelion", "13", "13,31", "Both faces vertical: a true 46° parhelion on the parhelic circle, 45.7° from the light at the horizon. Not the 46° parhelion of branched plates."), ("upper prism-basal 46° {V} arc", "41", "41,51", "Above the light on both sides."), ("lower prism-basal 46° {V} arc", "71", "71,81", "Mirror-image partner of the one above."),
       ("lower basal-prism 46° {V} arc", "17", "17,18", "Below the light on both sides."), ("upper basal-prism 46° {V} arc", "14", "14,15", "Mirror-image partner of the one above.")]
VW = [("N", "upper vex N arc"), ("alternate Parry", "upper vex alternate Parry arc"), ("alt Parry", "upper vex alt Parry arc"), ("ridge", "upper vex ridge arc")]
def sg(x): return f"{round(x):+d}°".replace("-", "−").replace("+0°", "0°")
def cl(c): return "above" if c < 1 else "below" if c > 179 else f"{c}°"

CHECK = [
 ("Upper and lower Lowitz arc", "Hold for light above the horizon. For light below it, 35 touches the 22° halo below the light and 46 above it."),
 ("Upper and lower in the alternate family (dashes in the paper's table)", "They can be filled in, and they are the other way round: 35 touches the 22° halo on the lower side, 46 on the upper side, 57 stays at the side (see Contact points)."),
 ("The dual-path 46° arc is tangent at all light elevations (paper)", "Confirmed: straight above and straight below the light, 0–90°."),
 ("Four alternate 46° arcs, two of them replicas of the 46° lateral arcs (paper)", "Confirmed. 13 is the supralateral one (column raypath 31) and 31 the infralateral one (column 13): the wedge has the same positions in both crystals."),
 ("120° arcs: nine raypaths, six arcs", "Marko's finding, confirmed by simulating every raypath at light elevations of 5°, 20° and 40°. The prism-face and the basal-adjacent raypaths draw the same three arcs: 3568 = b56b, 4673 = b34b, 5784 = b45b. The basal-alternate ones draw three others. The flip versions do the same. An earlier note here, that all of them lie in one place, was wrong: they share the rule that turns the light by 120°, but each raypath is open for other tilt directions of the crystal, and so they run through the 120° parhelion in different directions."),
 ("Why adj and alt cover the prism-face raypaths too", "What counts is the pair of reflecting prism faces. 3568 reflects from 5 and 6, which are adjacent, as 3 and 4 are in b34b. Raypaths through prism faces that reflect from alternate faces (3574 and others) exist but carry about a thousandth of the light."),
 ("Letters of the 120° arcs", "One letter for what looks the same, whatever the faces (Marko). The prism-face raypaths keep their order, so the basal-adjacent ones become b56b = A, b34b = B, b45b = C, and the observed flip arc stays C. Each alt arc runs between two adj arcs, so none has a clear counterpart there, and they keep the order of Marko's list: b35b, b46b, b57b."),
 ("120° arcs in the alternate orientation", "The same six arcs, but exchanged: adjacent faces draw there what alternate faces draw in the classic orientation, and the other way round (simulated at light elevations of 5°, 20° and 40°, plain and flip). By the rule same look, same letter, the raypaths of A and B change places against the classic orientation: adj A = 4673, b34b and looks like the classic alt A. In adj B the prism-face raypath 3568 all but stops when the light is above about 30° (above about 40° in the flip arc), and b56b goes on alone. The word adj or alt still tells the faces, so a name does not promise the same look in both orientations."),
 ("Convex and concave Liljequist arc (Log VLA, CLA)", "Settled by Marko (25 Dec 2026): concave = 3b5 (A), convex = 4b6 (B). 5b7 (C) is convex too; his list calls it the sharp Liljequist arc (SLA). The list has the raypaths of the first two the other way round, which is older."),
 ("3b5 shoots past the Parry arc 35", "Marko has photos of it and suspects that the orientation is not exactly the theoretical one, which the basal reflection would bring out. The size of the effect fits: if the spin axis is 1° off the horizontal, 3b5 moves by about 0.7–1° near the place where it should touch, but the Lowitz arc 35 only by about 0.3°. Axes that tilt at random would only blur the arc; to bend it, the tilt has to go with the spin angle."),
 ("Flip-parhelic arcs are not mirror images of the Lowitz arcs", "The basal face that reflects is tilted with the crystal. The light of 5b7 even reaches the flipsun, while the mirror image of the middle Lowitz arc stays at least 21.8° from it."),
 ("Circles and point arcs of the spinning orientations (Marko)", "Lowitz: flip parhelic circle, helic arc, flipanthelic arc. Column: parhelic circle, fliphelic arc, Tricker arc. Parry makes all six. The Log's Lowitz parhelic circle (LPC) does not exist; Marko's list has the flip parhelic circle in its place, observed, under the code LFPC, which the plate lower flip parhelic circle uses already. By the trace the alternate orientation makes a parhelic circle, a 30° helic arc and a flipanthelic arc of its own (blue rows)."),
 ("Not listed yet", "The rest of the alternate orientation: flip-parhelic arcs. The 98° and 142° arcs of both orientations."),
]

def head(ws, hs):
    for c, h in enumerate(hs, 1): x = ws.cell(1, c, h); x.font = B9; x.alignment = WRAP
def put(ws, r, vals, fill_=None):
    for j, v in enumerate(vals, 1):
        c = ws.cell(r, j, v); c.font = N9; c.alignment = WRAP
        if fill_: c.fill = fill_
def widths(ws, w):
    for k, x in enumerate(w): ws.column_dimensions[ws.cell(1, k + 1).column_letter].width = x

def main():
    wb = Workbook(); lg = wb.active; lg.title = "How to fill in"
    pv = wb.create_sheet("Preview"); ws = wb.create_sheet("Lowitz and alternate Lowitz"); sc = wb.create_sheet("Schemes"); op = wb.create_sheet("Options"); vp = wb.create_sheet("Alternate Parry")
    ol = wb.create_sheet("Orientation letters"); sb = wb.create_sheet("Suborientations"); cp = wb.create_sheet("Contact points"); ck = wb.create_sheet("Checked")
    head(ws, ["code"] + HDR + ["Raypath", "What it is", "Observation status", "Group", "Family", "Orientation class", "Rare", "Log code", "Search aliases"])
    for k, x in enumerate(R):
        o = "Lowitz orientation" if x["ori"] == "F" else "Alternate Lowitz orientation"
        put(ws, k + 2, [x["code"]] + x["t"] + [x["ray"], x["what"], x["st"], "LOWITZ", famhead(x), o, "yes", x["log"], x["alias"]])
        ws.cell(k + 2, 9).number_format = "@"
        for b in x["blue"]: ws.cell(k + 2, 2 + b).fill = BLUE
    widths(ws, [7, 30, 30, 34, 32, 32, 32, 18, 16, 50, 11, 10, 28, 24, 6, 8, 36]); ws.freeze_panes = "B2"
    cols = [(s, SCH[s], {}) for s in range(7)]
    cols += [(1, f"Letters · {FAM[i][0]}", dict(fam=i, **({"w46": 2} if i == 1 else {}))) for i in (1, 2)] + [(1, f"Letters · {AX[i][0]}", dict(ax=i)) for i in range(1, 7)]
    cols += [(0, "Upper & lower · parhelic · edge / face", dict(fam=1, ax=4)), (2, "Axis faces · parhelic · alt", dict(fam=1, ax=2)), (3, "Parallel & perpendicular · perp", dict(perp=1)), (1, "Letters · Liljequist", dict(flip=1)), (1, "Letters · parhelic · Nurminen-Laukkanen-Ji", dict(fam=1, ax=5)), (1, "Letters · parhelic · S / U · full words", dict(fam=1, ax=6, words=1))]
    head(pv, ["code"] + [c[1] for c in cols])
    for k, x in enumerate(R): put(pv, k + 2, [x["code"]] + [None if x["t"][s] is None else fill(x["t"][s], **o) for s, _, o in cols], GREY)
    fr = len(R) + 3; pv.cell(fr, 1, "Family headings").font = B9
    for i, h in enumerate(dict.fromkeys(famhead(x) for x in R)): put(pv, fr + 1 + i, [None] + [fill(h, **o) for s, _, o in cols])
    widths(pv, [15] + [34] * len(cols)); pv.freeze_panes = "B2"
    head(sc, ["Column header (exactly as in the group tab)", "Title shown to readers", "Idea in a sentence or two", "Strengths", "Weaknesses", "Column in the paper's table", "Proposed by"])
    for k in range(7): put(sc, k + 2, [HDR[k], SCH[k], *TXT[k]])
    widths(sc, (34, 24, 80, 44, 50, 14, 18))
    head(op, ["Choice", "Option", "Example", "Idea", "Strengths", "Weaknesses", "Proposed by"]); r = 2
    for ch, os_ in OPTS:
        for o in os_: put(op, r, [ch, *o], BLUE if o[-1] == CL else None); r += 1
    widths(op, (28, 24, 44, 50, 40, 50, 18)); op.freeze_panes = "C2"
    head(vp, ["code"] + [f"Name · {w}" for w, _ in VW] + ["Orientation-raypath", "Raypaths", "Light elevation", "Touches the halo at light elevation", "What it is", "Mirror-image partner"])
    r = 2; vc = {}
    rows = [(f"{'upper' if n == '1' else 'lower'} {sh} {{V}} arc", main_, rp, wh) for sh, n, main_, rp, _, wh in V] + [(a, b, c, d) for a, b, c, d in V46]
    PART = {1180: 1181, 1182: 1183, 1184: 1185, 1187: 1188, 1189: 1190}; PART.update({b: a for a, b in list(PART.items())})
    for k, (nm, main_, rp, wh) in enumerate(rows):
        f = VF[main_]; c = 1180 + k
        put(vp, r, [c] + [nm.replace("{V}", w) for w, _ in VW] + ["alt Par " + rp, rp, f"{sg(f['lo'])} to {sg(f['hi'])}", sg(f["at"]), wh, PART.get(c)]); vp.cell(r, 7).number_format = "@"; r += 1
    for t in ["Not observed; listed as theoretical halos. The names are interim. Vex, vexcave and deepcave after Marko's simulations (73, 35, 84); vexcave is vex at most light elevations and shallowcave with the light near the zenith or nadir, N for the orientation after his orientation letters.",
              "Face numbers: 3 and 6 vertical, 4 and 5 the upper sloping faces, 7 and 8 the lower ones. A mirror-image partner is found by changing 4 to 8 and 5 to 7.",
              "Upper and lower are relative to the light.",
              "\"Ridge\": the crystal has an edge on top, like the ridge of a roof, where a Parry crystal has a flat top. It is a word where the N is a letter."]:
        r += 1; vp.cell(r, 1, t).font = N9
    widths(vp, (7, 32, 42, 36, 34, 16, 10, 16, 14, 60, 10)); vp.freeze_panes = "B2"
    head(ol, ["Orientation", "Letter", "Why", "Proposed by"])
    for k, x in enumerate(LET): put(ol, k + 2, x, BLUE if x[-1] == CL else None)
    for i, t in enumerate(["Marko's rule: the letter draws the crystal, and it is never the first letter of the orientation's name. O, Z and N are his; the rest are Claude's proposals, which he accepted.",
                           "Z and N show the end of the crystal, I and H its side, where the main axis is seen. Turning the letter by 90° turns the crystal: Z to N, I to H. Rounding it sets the crystal spinning: Z to S, N to U.",
                           "Weak point: I and O are easily read as 1 and 0, above all next to a raypath (I 13).",
                           "In halo names the letter goes in front of the family word (U parhelic arc A), so that it is not taken for the shape of the arc. This is why V was dropped."]): ol.cell(len(LET) + 3 + i, 1, t).font = N9
    widths(ol, (38, 24, 70, 28))
    head(sb, ["Suborientation", "Meaning", "Shown as"])
    for k, x in enumerate(SUB): put(sb, k + 2, x)
    for i, t in enumerate(["For the Log: clicking a Lowitz halo opens these choices. Plate, intermediate and Parry can be chosen together: Lowitz A (plate, Parry). Full rules out the rest.",
                           "One halo in the count, whatever is chosen, for now. The choice is stored beside the halo, so the counting rule can be changed later without touching the records.",
                           "\"Full\" rather than \"spin\": plate, intermediate and Parry are crystals that swing about the same axis, so spin would be true of all four. Full says that all angles are there.",
                           "The six Log codes PLLOA–PLLOC and PALOA–PALOC become LOA–LOC with the suborientation.",
                           "The suborientation can be read from the place of the arc: the last column of Contact points gives the tilt of the crystals that light up the contact."]): sb.cell(len(SUB) + 3 + i, 1, t).font = N9
    widths(sb, (18, 80, 26))
    H = ["1", "10", "20", "30", "40", "50", "60", "70"]
    head(cp, ["Arc", "Raypath", "Detaches from its halo at", "Light up to"] + [f"light {h}°" for h in H] + ["Tilt of the crystals at the contact, light 1° / 10° / 20° / 30° / 40° / 50° / 60° / 70°"])
    keys = [("classic", x) for x in R if x["ori"] == "F" and x["fam"] in ("22° refraction", "46° refraction")] + [("alt", x) for x in R if x["ori"] == "G" and x["fam"] in ("22° refraction", "46° refraction")]
    for k, (kd, x) in enumerate(keys):
        f = FACT[f"{kd} {x['ray'].split(',')[0]}"]; con = f["contact"]
        def mean(h, i):
            v = sorted(con.get(h, []));
            if not v: return []
            g = [[v[0]]]
            for a in v[1:]: (g[-1].append(a) if a[0] - g[-1][-1][0] <= 15 else g.append([a]))
            return [round(sum(y[i] for y in z) / len(z)) for z in g]
        put(cp, k + 2, [fill(x["t"][1]), x["ray"], "never" if f["detach"] is None else f"{f['detach']:.0f}°", f"{f['light']:.0f}°"] + [" and ".join(cl(c) for c in mean(h, 0)) or "–" for h in H]
            + [" / ".join(" and ".join(f"{t}°" for t in mean(h, 1)) or "–" for h in H)])
    for i, t in enumerate(["Where the arc touches the 22° or 46° halo: angle around the light, 0° = straight above, 90° = at the side, 180° = straight below, the same on both sides. A dash: no contact any more. Exact ray geometry, n = 1.31.",
                           "Tilt: how far the crystal is from the plate position; 90° is the Parry (or alternate Parry) position. The 22° arcs detach at the light elevation where the Parry arc of the same raypath touches the halo: 49°, 71° and 11°, and 41°, 19° and 79° in the alternate orientation. The tilts of the dual-path 46° arc are those of raypath 13; for 31 they are 90° minus these."]): cp.cell(len(keys) + 3 + i, 1, t).font = N9
    widths(cp, [30, 9, 12, 10] + [13] * 8 + [70]); cp.freeze_panes = "B2"
    head(ck, ["Subject", "What the ray geometry says"])
    for k, x in enumerate(CHECK): put(ck, k + 2, x)
    widths(ck, (50, 120))
    lines = ["How this workbook is laid out",
     "• Lowitz orientation (the spin axis goes through two prism edges) and alternate Lowitz orientation (through prism faces 3 and 6), together. Step 1 of the work order: a survey with naming options, not the final table.",
     "• Start with Preview: it shows the finished names. The main tab holds templates. {F22} and {G22} = the 22° arcs of the classic and the alternate orientation, {F46} and {G46} = the 46° arcs, {FF} = the flip-parhelic arcs, {F120} and {FF120} = the 120° arcs, {FLAT} and {GLAT} = the word for the classic and the alternate orientation, {FO} and {GO} = the name of the orientation, {T}, {M}, {P}, {adj}, {alt} = the small options. Options tells what fills them.",
     "• The orientation called Tricker orientation in the Log is called alternate Lowitz orientation here until its name is chosen: Tricker is not used in any halo name.",
     "• The Lowitz helic and flipanthelic arcs are named after the orientation, as doppelgängers of the Parry ones, so the family word does not change them. The flip parhelic circle likewise.",
     "• Alternate Parry has its own tab, with interim names. Orientation letters has a one-letter name for every orientation. Suborientations has the plate / intermediate / Parry / full choice.",
     "• Blue cells and rows are Claude's additions, for Marko to judge. In the names of the alternate orientation they fill the dashes of the paper's table. Theoretical halos are included on purpose.",
     "• Checked lists what was tested by ray geometry, and the questions left open.",
     "• Codes 1100–1217 are placeholders.", STATUS, "• The Raypath columns are formatted as text. b = basal face, either one."]
    for r, t in enumerate(lines, 1): c = lg.cell(r, 1, t); c.font = B9 if r == 1 else N9; c.alignment = WRAP
    lg.column_dimensions["A"].width = 140
    wb.save(OUT); print("built", len(R), "rows")
    # checks: no open slots, no two halos with one name
    for s, lab, o in cols:
        n = [fill(x["t"][s], **o) for x in R if x["t"][s]]
        assert not [q for q in n if "{" in q], n
        d = {q for q in n if n.count(q) > 1}
        if d: print("same name twice in", lab, d)
if __name__ == "__main__": main()

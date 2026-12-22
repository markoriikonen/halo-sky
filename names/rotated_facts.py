"""Rotated Parry / Hastings arcs (and their flip arcs) from Marko's sheet, raypaths written out in full and checked."""
import re, sys
sys.path.insert(0, "/home/claude/names")
from openpyxl import load_workbook
from parry_family import mir, canon

SHEET = "/home/claude/names/in/rot.xlsx"
MOTHERS = ["A1", "A2", "B1", "B2", "C1", "C2"]          # = 35 64 53 46 48 57

def expand(cell):
    """'3457,567,537' -> ['3457','3567','3537']: a shortened raypath repeats the first raypath's opening hits"""
    parts = [p.strip() for p in str(cell).split(",")]
    first = parts[0]
    return [p if len(p) == len(first) else first[:len(first) - len(p)] + p for p in parts]

def read_blocks():
    ws = load_workbook(SHEET)["Sheet1"]
    blocks, cur = {}, None
    for r in range(1, ws.max_row + 1):
        a = ws.cell(r, 1).value
        if a in ("alphas & num", "descriptive", "successive letter MIR pairs"): cur = a; continue
        if not a or a.strip().endswith("arcs"): continue
        name = re.sub(r"\s+", " ", a).strip()
        blocks.setdefault(cur, []).append((name, expand(ws.cell(r, 2).value), ws.cell(r, 7).value and re.sub(r"\s+", " ", ws.cell(r, 7).value).strip(), expand(ws.cell(r, 8).value)))
    return blocks

def turn(rp):
    """one face counterclockwise round the cross-section (3 4 5 6 7 8); basal faces stay"""
    return "".join({"3": "4", "4": "5", "5": "6", "6": "7", "7": "8", "8": "3"}.get(ch, ch) for ch in rp)

if __name__ == "__main__":
    B = read_blocks()
    order = [(m, d) for m in MOTHERS[::2] for d in "ab"]           # sheet order: A1a A2a A1b A2b ... with MIR pairs adjacent
    alph = B["alphas & num"]
    # Parry rows are the first 12 of each block, Hastings the next 12
    for blk in B:
        print(blk, len(B[blk]))
    names = ["A1a", "A2a", "A1b", "A2b", "B1a", "B2a", "B1b", "B2b", "C1a", "C2a", "C1b", "C2b"]
    P = {n: alph[i][1] for i, n in enumerate(names)}
    PF = {n: alph[i][3] for i, n in enumerate(names)}
    H = {n: alph[12 + i][1] for i, n in enumerate(names)}
    HF = {n: alph[12 + i][3] for i, n in enumerate(names)}
    D = {n: B["descriptive"][i][1] for i, n in enumerate(names)}
    DH = {n: B["descriptive"][12 + i][1] for i, n in enumerate(names)}
    M = {n: B["successive letter MIR pairs"][i][1] for i, n in enumerate(names)}
    print("\nwhere the three blocks disagree (Parry):")
    for n in names:
        if not (P[n] == D[n] == M[n]): print(" ", n, "alphas", P[n], "| descriptive", D[n], "| MIR", M[n])
    print("Hastings blocks vs Parry with basal 1 after the first hit:")
    for n in names:
        want = [p[0] + "1" + p[1:] for p in D[n]]
        for lab, got in (("alphas", H[n]), ("descriptive", DH[n])):
            if got != want: print(" ", n, lab, got, "expected", want)
    for n in names:
        want = [p[0] + "1" + p[1:] for p in PF[n]]
        if HF[n] != want: print("  flip", n, HF[n], "expected", want)
    print("\nMIR partners (1 <-> 2):")
    for x in ("A", "B", "C"):
        for d in "ab":
            a, b = D[f"{x}1{d}"], D[f"{x}2{d}"]
            print(" ", x, d, all(mir(p) == q for p, q in zip(a, b)), "| flip", sorted(map(mir, PF[f"{x}1{d}"])) == sorted(PF[f"{x}2{d}"]))
    print("\nrotation of the general (last) raypaths, rotation order A35 B46 C57 D64 E53 F48:")
    rot = ["A1", "B2", "C2", "A2", "B1", "C1"]
    for d in "ab":
        for src in (("alphas", P), ("descriptive", D)):
            seq = [src[1][m + d][-1] for m in rot]
            x, ok = seq[0], True
            for i in range(1, 7):                  # keep turning the raw raypath; each step must land on the next arc
                x = turn(x); ok = ok and canon(x) == canon(seq[i % 6])
            print(f"  {d} ({'rb' if d == 'a' else 'br'}) from {src[0]}: {' '.join(seq)} -> cycle holds: {ok}")
    seqf = [PF[m + "a"] for m in rot]
    print("  flip a:", seqf, " turn(358) =", turn("358"))

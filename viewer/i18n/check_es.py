"""check_es.py  -  list the English texts of viewer/template.html that have no Spanish entry in es.json (and entries no longer used).

Run:   python viewer/i18n/check_es.py

It reads T("…") calls, the arrays and tables that go through T, and the text written in the page's HTML.
A few internal values inside T calls (such as "mid") show up as missing and can be ignored.
"""
import re, json, sys, html
from html.parser import HTMLParser
from pathlib import Path
here = Path(__file__).resolve().parent
P = here.parent / "template.html"
ES = here / "es.json"
t = open(P, encoding="utf-8").read()
s0 = t.index("<script>\n// ---- language")
script = t[s0:]
keys = []
def add(k):
    k = k.encode().decode("unicode_escape").encode("latin-1").decode("utf-8") if "\\" in k else k
    if k not in keys: keys.append(k)

# 1. T( first-argument string literals
for m in re.finditer(r'\bT\(', script):
    i, depth, start = m.end(), 1, m.end()
    while i < len(script) and depth:
        c = script[i]
        if c in "([{": depth += 1
        elif c in ")]}": depth -= 1
        elif c == "," and depth == 1: break
        elif c == '"':
            j = i + 1
            while script[j] != '"':
                j += 2 if script[j] == "\\" else 1
            i = j
        i += 1
    arg = script[start:i]
    for lit in re.findall(r'"((?:[^"\\]|\\.)*)"', arg):
        add(lit)
# 2. arrays and tables whose items go through T
for name in ["LOWCLS_LAB", "names", "TYPE_LAB"]:
    m = re.search(r'const ' + name + r' = \[([^\]]*)\]\.map\(s => T\(s\)\)', script)
    for lit in re.findall(r'"([^"]*)"', m.group(1)): add(lit)
m = re.search(r'const D_SYMNAME = \{(.*?)\};', script, re.S)
for lit in re.findall(r':\s*"([^"]*)"', m.group(1)): add(lit)
m = re.search(r'const D_CLASSES = \[([^\]]*)\]', script)
for lit in re.findall(r'"([^"]*)"', m.group(1)): add(lit)
for name in ["rname", "lname"]:
    m = re.search(r'const ' + name + r' = \{(.*?)\};', script)
    for lit in re.findall(r'"([^"]*)"', m.group(1)): add(lit)
for lit in ["sun", "moon", "artificial light", "High", "Mid", "Low", "Punch hole cloud", "Ice fog", "Contrail", "Thrown snow", "Falling from trees",
            "Snow surface", "Ice surface", "Bare ground", "Twigs", "Windshield", "planet", "fireball"]:
    add(lit)
# 3. static page text
class TP(HTMLParser):
    def __init__(s):
        super().__init__(); s.skip = 0; s.th = 0; s.stack = []
    def handle_starttag(s, tag, attrs):
        a = dict(attrs)
        if tag in ("svg", "script", "style") or a.get("data-th") or a.get("id") == "langsw": s.skip += 1; s.stack.append(tag)
        elif s.skip: s.stack.append(tag)
        for k in ("placeholder", "aria-label", "title"):
            if a.get(k) and not s.skip: add(a[k])
        if a.get("data-th"): add(a["data-th"])
    def handle_endtag(s, tag):
        if s.skip and s.stack and s.stack[-1] == tag:
            s.stack.pop()
            if tag in ("svg", "script", "style") or not s.stack or True:
                pass
    def handle_data(s, d):
        if not s.skip and d.strip(): add(d.strip())
body = t[t.index('<div class="wrap">'):s0]
# simple skip handling: drop data-th blocks, svg and the switch before parsing
body = re.sub(r'<(p|div|span)[^>]*data-th="[^"]*"[^>]*>.*?</\1>', lambda m: re.search(r'data-th="([^"]*)"', m.group(0)).group(0), body, flags=re.S)
body = re.sub(r'<svg.*?</svg>', '', body, flags=re.S)
body = re.sub(r'<span class="langsw".*?</span></nav>', '</nav>', body, flags=re.S)
for k in re.findall(r'data-th="([^"]*)"', body): add(k)
p = TP(); p.feed(body)
add(re.search(r'<title>(.*?)</title>', t).group(1))
add(html.unescape(re.search(r'<meta name="description" content="([^"]*)"', t).group(1)))
skip = {"Halo Sky Atlas", "Halo Sky Gram", "×", "+", "−", "⟲", "▶", "0%", "100%", "Fingerprints"} - {"Fingerprints"}
keys = [k for k in keys if k not in skip and re.search(r'[A-Za-z]', k) and not re.fullmatch(r'[\d\s%°.,–-]+', k)]
try:
    es = json.load(open(ES, encoding="utf-8"))
except FileNotFoundError:
    es = {}
missing = [k for k in keys if k not in es]
unused = [k for k in es if k not in keys and not k.startswith("_")]
print(len(keys), "keys;", len(missing), "missing;", len(unused), "unused")
for k in missing: print("MISSING:", k)
for k in unused: print("UNUSED:", k)

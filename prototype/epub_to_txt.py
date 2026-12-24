import re, sys, zipfile, warnings
from bs4 import BeautifulSoup
warnings.filterwarnings("ignore")
epub = sys.argv[1]; out = sys.argv[2]
files = ["part2_split_000","part2_split_001","part2_split_002","part3_split_000","part3_split_001","part4_split_000","part4_split_001"]
z = zipfile.ZipFile(epub)
items = []
for f in files:
    s = BeautifulSoup(z.read(f"OEBPS/{f}.xhtml").decode("utf-8"), "lxml")
    for el in s.find_all(["p", "h2"]):
        t = re.sub(r"\s+", " ", el.get_text()).strip()
        if t: items.append((el.name, t))
# stop before the appendices
expanded = []
for n, t in items:
    m = re.match(r"((?:=\s*)+)(\S.*)", t)
    if n == "p" and m and not re.fullmatch(r"(=\s*)+", t):
        expanded.append(("p", "= = = = = =")); expanded.append(("p", m.group(2)))
    else:
        expanded.append((n, t))
items = expanded
stop = next(i for i, (n, t) in enumerate(items) if t.startswith("Appendix I:"))
items = items[:stop]
BOOKS = {"Book 1 DUNE": "Book One: Dune.", "Book Two MUAD’DIB": "Book Two: Muad’Dib.", "Book Three THE PROPHET": "Book Three: The Prophet."}
def clean(t):
    t = t.replace("-?", "-")
    t = re.sub(r"\s‘(d|ll|s|t|re|ve|m)\b", r"’\1", t)
    return t
chapters, cur, pending_book = [], None, None
for n, t in items:
    if n == "h2":
        pending_book = BOOKS[re.sub(r"\s+", " ", t)]; continue
    if re.fullmatch(r"(=\s*)+", t):
        if cur: chapters.append(cur)
        cur = []; continue
    if cur is None: continue
    cur.append(clean(t))
if cur: chapters.append(cur)
chapters = [c for c in chapters if c]
# re-walk to attach book headings to the first chapter of each book
book_starts = {}
ci, started = -1, False
for n, t in items:
    if n == "h2": pending = BOOKS[re.sub(r"\s+", " ", t)]; started = False; continue
    if re.fullmatch(r"(=\s*)+", t): started = True; continue
buf = []
heads, ci, pend = {}, -1, None
seg_has = False
for n, t in items:
    if n == "h2": pend = BOOKS[re.sub(r"\s+", " ", t)]; continue
    if re.fullmatch(r"(=\s*)+", t): seg_has = False; continue
    if not seg_has:
        ci += 1; seg_has = True
        if pend: heads[ci] = pend; pend = None
lines = []
for i, c in enumerate(chapters):
    lines.append(f"## Chapter {i+1}")
    body = []
    if i == 0: body.append("Dune. By Frank Herbert.")
    if i in heads: body.append(heads[i])
    for p in c:
        m = re.search(r"\s[-–]\s?from\s(.+)$", p)
        if m:  # epigraph attribution -> own paragraph
            body.append(p[:m.start()].strip())
            body.append("From " + m.group(1).strip().rstrip(".") + ".")
        else:
            body.append(p)
    lines.append("\n\n".join(body)); lines.append("")
open(out, "w", encoding="utf-8").write("\n".join(lines))
txt = "\n".join(lines)
print("chapters:", len(chapters), "| book heads at chapters:", sorted(k+1 for k in heads))
print("chars:", len(txt), "| utf8 bytes:", len(txt.encode()))

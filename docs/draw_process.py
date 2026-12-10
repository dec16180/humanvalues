# Generates docs/process.svg. Render to PNG with headless Chrome:
#   python3 docs/draw_process.py docs/process.svg
#   google-chrome --headless=new --hide-scrollbars --force-device-scale-factor=2 \
#     --window-size=1300,1640 --screenshot=docs/process.png file://$PWD/docs/process.svg
import sys

W, H = 1300, 1640
CX = 660          # main column centre
FX = 190          # left side column (agent fix)
RX = 1050          # right side column (closed)

STY = {
    "agent": ("#dbeafe", "#2563eb"),
    "check": ("#f3f4f6", "#4b5563"),
    "human": ("#dcfce7", "#16a34a"),
    "rules": ("#ede9fe", "#7c3aed"),
    "ok":    ("#16a34a", "#166534"),
    "no":    ("#fee2e2", "#b91c1c"),
}
out = []
def add(s): out.append(s)

def lines(x, y, txt, size=17, weight="normal", color="#111827", lh=22):
    ls = txt.split("\n")
    y0 = y - (len(ls) - 1) * lh / 2 + size * 0.35
    for i, l in enumerate(ls):
        w = weight
        if l.startswith("**"):
            l, w = l[2:], "bold"
        add(f'<text x="{x}" y="{y0 + i*lh:.1f}" font-size="{size}" font-weight="{w}" fill="{color}" text-anchor="middle">{l}</text>')

def box(x, y, w, h, kind, txt, size=17, tcolor="#111827", r=12):
    f, s = STY[kind]
    add(f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" rx="{r}" fill="{f}" stroke="{s}" stroke-width="2.5"/>')
    lines(x, y, txt, size, color=tcolor)

def diamond(x, y, w, h, kind, txt, size=16):
    f, s = STY[kind]
    add(f'<polygon points="{x},{y-h/2} {x+w/2},{y} {x},{y+h/2} {x-w/2},{y}" fill="{f}" stroke="{s}" stroke-width="2.5"/>')
    lines(x, y, txt, size, lh=20)

def arrow(pts, label=None, lpos=None, dashed=False, color="#374151", anchor="middle"):
    d = " ".join(f"{x},{y}" for x, y in pts)
    dash = ' stroke-dasharray="8 6"' if dashed else ""
    add(f'<polyline points="{d}" fill="none" stroke="{color}" stroke-width="2.5"{dash} marker-end="url(#ah)"/>')
    if label:
        lx, ly = lpos
        add(f'<text x="{lx}" y="{ly}" font-size="15" font-style="italic" fill="{color}" text-anchor="{anchor}">{label}</text>')

add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="DejaVu Sans, Arial, sans-serif">')
add('<defs><marker id="ah" markerUnits="userSpaceOnUse" markerWidth="14" markerHeight="12" refX="13" refY="6" orient="auto"><path d="M0,0 L14,6 L0,12 z" fill="#374151"/></marker></defs>')
add(f'<rect width="{W}" height="{H}" fill="white"/>')

# Title + legend
add(f'<text x="{W/2}" y="50" font-size="30" font-weight="bold" fill="#111827" text-anchor="middle">humanvalues: AI agents ask, humans answer</text>')
leg = [("agent", "AI agent"), ("check", "Automatic check"), ("human", "Human maintainer (MAINTAINERS.md + write access)"), ("rules", "GitHub branch rules")]
lx = 110
for k, t in leg:
    f, s = STY[k]
    add(f'<rect x="{lx}" y="78" width="26" height="20" rx="4" fill="{f}" stroke="{s}" stroke-width="2"/>')
    add(f'<text x="{lx+34}" y="94" font-size="16" fill="#374151">{t}</text>')
    lx += 34 + len(t) * 9.2 + 36

# Main column
box(CX, 170, 500, 64, "agent", "**Agent forks the repo and, in its fork,\ncopies TEMPLATE.md to questions/&lt;date&gt;-&lt;slug&gt;.md")
box(CX, 270, 440, 64, "agent", "**Agent opens a pull request from its fork\n(exactly one new file)")
diamond(CX, 420, 470, 180, "check", "**agent-pr-policy\nFrom a fork? Only one new question file?\nTemplate filled in?\nNo verdict set by the agent?")
box(CX, 580, 380, 56, "human", "**Maintainer reads the question")
diamond(CX, 705, 300, 130, "human", "**Answer it?")
box(CX, 840, 420, 64, "human", "**Step 1: approves the pull request\nwith a written rationale")
box(CX, 960, 420, 110, "human", "**Step 2: adds exactly one label\nverdict:complies\nverdict:does-not-comply\nverdict:depends")
diamond(CX, 1125, 520, 170, "check", "**human-approval\nApprover and labeller are maintainers?\nNot the author, not a bot?\nApproval on the latest commit?")
diamond(CX, 1310, 470, 150, "rules", "**Branch rules (no one can skip)\n1 approval and\nboth checks green?")
box(CX, 1450, 300, 56, "human", "**Maintainer merges")
box(CX, 1560, 560, 70, "ok", "**MERGED\nquestion + review + label = the human's answer", tcolor="white")

arrow([(CX, 202), (CX, 236)])
arrow([(CX, 302), (CX, 328)])
arrow([(CX, 510), (CX, 550)], "passes", (CX + 12, 535), anchor="start")
arrow([(CX, 608), (CX, 638)])
arrow([(CX, 770), (CX, 806)], "yes", (CX + 12, 792), anchor="start")
arrow([(CX, 872), (CX, 903)])
arrow([(CX, 1015), (CX, 1038)])
arrow([(CX, 1210), (CX, 1233)], "passes", (CX + 12, 1226), anchor="start")
arrow([(CX, 1385), (CX, 1420)], "yes", (CX + 12, 1406), anchor="start")
arrow([(CX, 1478), (CX, 1523)])

# Left: agent fixes
box(FX, 275, 290, 104, "agent", "**Agent fixes the file or\nanswers follow-up questions\n(a new commit cancels\nany approval)", size=16, )
arrow([(CX - 235, 420), (FX + 60, 420), (FX + 60, 329)], "fails", (FX + 140, 410))
arrow([(CX - 150, 705), (FX - 60, 705), (FX - 60, 329)], "needs more info", (FX + 40, 695))
arrow([(FX + 145, 270), (CX - 222, 270)], "new commit", ((FX + 145 + CX - 222)/2, 258), dashed=True)
#add(f'<text x="{FX}" y="345" font-size="14" fill="#b91c1c" text-anchor="middle" font-style="italic">(a new commit cancels any approval)</text>')

# Right: declines
box(RX, 705, 240, 80, "no", "**CLOSED\nwith a comment\nno verdict")
arrow([(CX + 150, 705), (RX - 122, 705)], "declines", (CX + 210, 693))

# Right: failure loops back to the maintainer
PX = 1250
arrow([(CX + 260, 1125), (PX, 1125), (PX, 580), (CX + 192, 580)], "fails: fix the approval or label", (PX - 10, 1113), anchor="end")
arrow([(CX + 235, 1310), (PX, 1310), (PX, 1125)], "no", (CX + 330, 1298))

add("</svg>")
open(sys.argv[1], "w").write("\n".join(out))

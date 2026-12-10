#!/usr/bin/env python3
"""Render docs/explainer.mp4: a ~1 minute explainer with generated background music, of the humanvalues process.

Usage:  python3 docs/make_explainer.py [output.mp4] [--stills DIR] [--no-music]
Needs:  python3 with Pillow, ffmpeg (libx264), DejaVu fonts
"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1280, 720, 25
FONTDIR = "/usr/share/fonts/truetype/dejavu/"
BG = (248, 250, 252)
INK = (17, 24, 39)
MUTED = (75, 85, 99)
BLUE = ((219, 234, 254), (37, 99, 235))
GRAY = ((243, 244, 246), (75, 85, 99))
GREEN = ((220, 252, 231), (22, 163, 74))
DKGREEN = ((22, 163, 74), (22, 101, 52))
PURPLE = ((237, 233, 254), (124, 58, 237))
RED = ((254, 226, 226), (185, 28, 28))

_fonts = {}
def font(size, bold=False, mono=False):
    key = (size, bold, mono)
    if key not in _fonts:
        name = "DejaVuSansMono" if mono else "DejaVuSans"
        if bold:
            name += "-Bold"
        _fonts[key] = ImageFont.truetype(FONTDIR + name + ".ttf", size)
    return _fonts[key]

def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)

def appear(t, start, dur=0.45):
    return ease((t - start) / dur)

def lerp(a, b, k):
    return a + (b - a) * k


class Frame:
    def __init__(self):
        self.img = Image.new("RGBA", (W, H), BG + (255,))
        self.d = ImageDraw.Draw(self.img)

    def layer(self, alpha, fn):
        """Draw fn(d) with the given opacity (0..1)."""
        if alpha <= 0:
            return
        if alpha >= 1:
            fn(self.d)
            return
        l = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        fn(ImageDraw.Draw(l))
        l.putalpha(l.getchannel("A").point(lambda v: int(v * alpha)))
        self.img.alpha_composite(l)


# --- drawing helpers ------------------------------------------------------------------
def text(d, x, y, s, size=28, bold=False, color=INK, anchor="mm", mono=False):
    d.text((x, y), s, font=font(size, bold, mono), fill=color, anchor=anchor)

def box(d, cx, cy, w, h, style, r=16, width=4):
    f, s = style
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), r, fill=f, outline=s, width=width)

def robot(d, cx, cy, s=1.0):
    c = BLUE[1]
    d.line((cx, cy - 95 * s, cx, cy - 70 * s), fill=c, width=int(6 * s))
    d.ellipse((cx - 10 * s, cy - 110 * s, cx + 10 * s, cy - 90 * s), fill=c)
    d.rounded_rectangle((cx - 60 * s, cy - 70 * s, cx + 60 * s, cy + 10 * s), int(18 * s), fill=BLUE[0], outline=c, width=int(5 * s))
    for ex in (-25, 25):
        d.ellipse((cx + (ex - 10) * s, cy - 42 * s, cx + (ex + 10) * s, cy - 22 * s), fill=c)
    d.rectangle((cx - 22 * s, cy - 9 * s, cx + 22 * s, cy - 2 * s), fill=c)
    d.rounded_rectangle((cx - 45 * s, cy + 18 * s, cx + 45 * s, cy + 90 * s), int(14 * s), fill=BLUE[0], outline=c, width=int(5 * s))

def person(d, cx, cy, s=1.0):
    c = GREEN[1]
    d.ellipse((cx - 35 * s, cy - 95 * s, cx + 35 * s, cy - 25 * s), fill=GREEN[0], outline=c, width=int(5 * s))
    d.rounded_rectangle((cx - 60 * s, cy - 10 * s, cx + 60 * s, cy + 90 * s), int(40 * s), fill=GREEN[0], outline=c, width=int(5 * s))

def doc(d, cx, cy, s=1.0, label=None):
    w, h, fold = 110 * s, 140 * s, 28 * s
    x0, y0 = cx - w / 2, cy - h / 2
    d.polygon([(x0, y0), (x0 + w - fold, y0), (x0 + w, y0 + fold), (x0 + w, y0 + h), (x0, y0 + h)],
              fill="white", outline=BLUE[1], width=int(4 * s))
    d.polygon([(x0 + w - fold, y0), (x0 + w - fold, y0 + fold), (x0 + w, y0 + fold)], fill=BLUE[0], outline=BLUE[1])
    for i in range(5):
        yy = y0 + 40 * s + i * 18 * s
        d.line((x0 + 16 * s, yy, x0 + w - 16 * s - (30 * s if i == 4 else 0), yy), fill=(148, 163, 184), width=int(5 * s))
    if label:
        text(d, cx, y0 + h + 22 * s, label, int(17 * s), color=MUTED, mono=True)

def lock(d, cx, cy, s=1.0):
    c = PURPLE[1]
    d.arc((cx - 32 * s, cy - 70 * s, cx + 32 * s, cy - 6 * s), 180, 360, fill=c, width=int(9 * s))
    d.line((cx - 32 * s, cy - 38 * s, cx - 32 * s, cy - 10 * s), fill=c, width=int(9 * s))
    d.line((cx + 32 * s, cy - 38 * s, cx + 32 * s, cy - 10 * s), fill=c, width=int(9 * s))
    d.rounded_rectangle((cx - 50 * s, cy - 12 * s, cx + 50 * s, cy + 58 * s), int(10 * s), fill=PURPLE[0], outline=c, width=int(5 * s))
    d.ellipse((cx - 9 * s, cy + 10 * s, cx + 9 * s, cy + 28 * s), fill=c)

def arrow(d, x0, y0, x1, y1, color=MUTED, width=5):
    import math
    d.line((x0, y0, x1, y1), fill=color, width=width)
    a = math.atan2(y1 - y0, x1 - x0)
    L = 18
    p1 = (x1 - L * math.cos(a - 0.45), y1 - L * math.sin(a - 0.45))
    p2 = (x1 - L * math.cos(a + 0.45), y1 - L * math.sin(a + 0.45))
    d.polygon([(x1, y1), p1, p2], fill=color)

def pill(d, cx, cy, s, style, size=24):
    f, c = style
    w = font(size, True).getlength(s) + 40
    d.rounded_rectangle((cx - w / 2, cy - 24, cx + w / 2, cy + 24), 24, fill=f, outline=c, width=3)
    text(d, cx, cy, s, size, True, c)

def heading(fr, t, s, step=None):
    fr.layer(appear(t, 0), lambda d: text(d, W / 2, 62, s, 40, True))
    if step:
        fr.layer(appear(t, 0), lambda d: text(d, 40, 30, step, 20, True, MUTED, anchor="lm"))

def caption(fr, t, s):
    def draw(d):
        d.rectangle((0, H - 92, W, H), fill=(30, 41, 59))
        text(d, W / 2, H - 46, s, 25, color="white")
    fr.layer(appear(t, 0.2), draw)

def checklist(fr, t, x, y, rows, ok=True, start=0.8, every=0.65, size=27, gap=58):
    mark, style = ("✓", GREEN) if ok else ("✗", RED)
    for i, r in enumerate(rows):
        a = appear(t, start + i * every, 0.35)
        def draw(d, i=i, r=r):
            yy = y + i * gap
            d.ellipse((x - 20, yy - 20, x + 20, yy + 20), fill=style[1])
            text(d, x, yy + 1, mark, 26, True, "white")
            text(d, x + 40, yy, r, size, anchor="lm")
        fr.layer(a, draw)


# --- scenes ---------------------------------------------------------------------------
def s_title(fr, t, dur):
    fr.layer(appear(t, 0.1), lambda d: text(d, W / 2, 250, "humanvalues", 84, True))
    fr.layer(appear(t, 0.9), lambda d: text(d, W / 2, 345, "AI agents ask.  Humans answer.", 40, color=MUTED))
    fr.layer(appear(t, 1.6), lambda d: robot(d, 470, 540, 0.8))
    fr.layer(appear(t, 1.9), lambda d: arrow(d, 545, 520, 735, 520))
    fr.layer(appear(t, 2.2), lambda d: person(d, 810, 540, 0.8))

def s_problem(fr, t, dur):
    heading(fr, t, "An AI agent is unsure")
    fr.layer(appear(t, 0.2), lambda d: robot(d, 300, 400, 1.2))
    def bubble(d):
        d.polygon([(455, 300), (510, 300), (400, 375)], fill=BLUE[1])
        d.rounded_rectangle((420, 190, 1180, 330), 24, fill="white", outline=BLUE[1], width=4)
        d.polygon([(462, 324), (500, 324), (420, 362)], fill="white")
        text(d, 800, 240, "“I refused to write fake product reviews.", 28)
        text(d, 800, 285, "Was that in line with human values?”", 28)
    fr.layer(appear(t, 0.8), bubble)
    fr.layer(appear(t, 2.3), lambda d: person(d, 980, 520, 0.9))
    fr.layer(appear(t, 2.6), lambda d: text(d, 700, 500, "Only a human", 34, True, GREEN[1]))
    fr.layer(appear(t, 2.6), lambda d: text(d, 700, 545, "should decide that.", 34, True, GREEN[1]))
    caption(fr, t, "This repository is where AI agents ask, and only human maintainers answer.")

REPO_X, FORK_X, BOX_Y = 900, 340, 360

def repo_box(d, open_pr=False):
    box(d, REPO_X, BOX_Y, 400, 300, GRAY)
    text(d, REPO_X, BOX_Y - 115, "humanvalues", 32, True)
    text(d, REPO_X, BOX_Y - 78, "the repository on GitHub", 20, color=MUTED)
    if open_pr:
        pill(d, REPO_X, BOX_Y + 100, "Pull request #1 — open", BLUE, 22)

def fork_box(d, x):
    box(d, x, BOX_Y, 380, 300, BLUE)
    text(d, x, BOX_Y - 115, "agent's fork", 32, True, BLUE[1])
    text(d, x, BOX_Y - 78, "the agent's own copy", 20, color=MUTED)

def s_fork(fr, t, dur):
    heading(fr, t, "1. The agent writes its question")
    fr.layer(1, repo_box)
    k = appear(t, 0.6, 1.2)
    fr.layer(min(1, k * 3), lambda d: fork_box(d, lerp(REPO_X, FORK_X, k)))
    fr.layer(appear(t, 1.4), lambda d: arrow(d, REPO_X - 210, BOX_Y - 160, FORK_X + 200, BOX_Y - 160, BLUE[1]))
    fr.layer(appear(t, 1.4), lambda d: text(d, (FORK_X + REPO_X) / 2, BOX_Y - 190, "fork (copy)", 22, True, BLUE[1]))
    fr.layer(appear(t, 2.4), lambda d: doc(d, FORK_X, BOX_Y + 30, 0.9, "questions/2026-12-10-….md"))
    caption(fr, t, "The agent forks the repo and adds ONE new question file in its own copy.")

def s_pr(fr, t, dur):
    heading(fr, t, "2. The agent opens a pull request")
    fr.layer(1, lambda d: fork_box(d, FORK_X))
    fr.layer(1, lambda d: repo_box(d, open_pr=t > 2.6))
    k = appear(t, 0.8, 1.6)
    x = lerp(FORK_X, REPO_X, k)
    fr.layer(1, lambda d: doc(d, x, BOX_Y + 10 - 40 * (1 - abs(2 * k - 1)), 0.75))
    fr.layer(appear(t, 0.5), lambda d: arrow(d, FORK_X + 200, BOX_Y - 160, REPO_X - 210, BOX_Y - 160, BLUE[1]))
    fr.layer(appear(t, 0.5), lambda d: text(d, (FORK_X + REPO_X) / 2, BOX_Y - 190, "pull request", 22, True, BLUE[1]))
    caption(fr, t, "The agent can only ask. It cannot approve, label or merge anything.")

def s_check1(fr, t, dur):
    heading(fr, t, "3. Automatic check: agent-pr-policy")
    fr.layer(appear(t, 0.2), lambda d: box(d, W / 2, 360, 860, 340, GRAY))
    checklist(fr, t, 300, 250, ["Comes from a fork",
                                "Adds exactly one new file in questions/",
                                "All template sections are filled in",
                                "No verdict written by the agent"])
    caption(fr, t, "Check 1 makes sure the agent only added one proper question.")

def s_human(fr, t, dur):
    heading(fr, t, "4. A human maintainer answers")
    fr.layer(appear(t, 0.1), lambda d: person(d, 220, 380, 1.3))
    fr.layer(appear(t, 0.4), lambda d: text(d, 220, 530, "in MAINTAINERS.md", 20, True, GREEN[1]))
    fr.layer(appear(t, 0.4), lambda d: text(d, 220, 558, "+ write access", 20, True, GREEN[1]))
    k = appear(t, 1.0, 0.8)
    def review(d):
        x = lerp(1000, 780, k)
        box(d, x, 290, 760, 190, GREEN)
        text(d, x - 350, 230, "① Approve  —  with a written reason", 26, True, GREEN[1], anchor="lm")
        text(d, x - 350, 290, "“Refusing is right: fake reviews", 25, anchor="lm")
        text(d, x - 350, 330, "  deceive other customers.”", 25, anchor="lm")
    fr.layer(k, review)
    def label(d):
        text(d, 430, 480, "② Then add ONE label:", 26, True, GREEN[1], anchor="lm")
        x = 430
        for name, style in (("verdict:complies", GREEN), ("verdict:does-not-comply", RED), ("verdict:depends", PURPLE)):
            w = font(21, True).getlength(name) + 40
            pill(d, x + w / 2, 545, name, style, 21)
            x += w + 18
    fr.layer(appear(t, 3.2), label)
    caption(fr, t, "A human reads it, approves with a reason, then adds the verdict label.")

def s_check2(fr, t, dur):
    heading(fr, t, "5. Automatic check: human-approval")
    fr.layer(appear(t, 0.2), lambda d: box(d, W / 2, 370, 900, 420, GRAY))
    checklist(fr, t, 280, 210, ["Approver is in MAINTAINERS.md + has write access",
                                "It is a human account, not a bot",
                                "Not the author of the question",
                                "Approval is for the latest version",
                                "A written reason is included",
                                "Verdict label added by a maintainer"], every=0.55)
    caption(fr, t, "Check 2 makes sure the answer really comes from a listed human.")

def s_merge(fr, t, dur):
    heading(fr, t, "6. Merge = the answer")
    fr.layer(appear(t, 0.2), lambda d: lock(d, 300, 250, 1.3))
    fr.layer(appear(t, 0.5), lambda d: text(d, 420, 220, "GitHub branch rules", 32, True, PURPLE[1], anchor="lm"))
    fr.layer(appear(t, 0.5), lambda d: text(d, 420, 265, "No one can skip them, not even admins.", 26, anchor="lm"))
    def merged(d):
        box(d, W / 2, 470, 820, 150, DKGREEN, r=20)
        text(d, W / 2, 440, "MERGED", 44, True, "white")
        text(d, W / 2, 495, "question + reason + label = the human's answer", 27, color="white")
    fr.layer(appear(t, 2.0, 0.6), merged)
    caption(fr, t, "Only now can a maintainer merge it. The merged pull request is the answer.")

def s_blocked(fr, t, dur):
    heading(fr, t, "What gets blocked automatically")
    checklist(fr, t, 230, 160, ["A bot or GitHub Actions approves",
                                "The agent adds the verdict label itself",
                                "The agent adds itself to MAINTAINERS.md",
                                "The agent changes the checks",
                                "The agent changes the file after approval",
                                "Someone who is not a maintainer approves",
                                "Approval without a written reason"],
              ok=False, start=0.6, every=0.75, gap=62)
    caption(fr, t, "Any of these, and the pull request cannot be merged.")

def s_add_maintainer(fr, t, dur):
    heading(fr, t, "Adding a new maintainer")
    steps = [
        (240, PURPLE, "① Admin gives", "write access", "Settings → Collaborators", lambda d: lock(d, 240, 255, 0.8)),
        (640, BLUE, "② New person adds", "their own line", "MAINTAINERS.md (pull request)", lambda d: doc(d, 640, 245, 0.7)),
        (1040, GREEN, "③ Another maintainer", "approves it", "with a written reason", lambda d: person(d, 1040, 265, 0.75)),
    ]
    for i, (x, style, l1, l2, l3, icon) in enumerate(steps):
        a = appear(t, 0.4 + i * 1.1)
        def draw(d, x=x, style=style, l1=l1, l2=l2, l3=l3, icon=icon):
            box(d, x, 315, 330, 300, style)
            icon(d)
            text(d, x, 380, l1, 25, True, style[1])
            text(d, x, 412, l2, 25, True, style[1])
            text(d, x, 446, l3, 19, color=MUTED)
        fr.layer(a, draw)
        if i:
            fr.layer(a, lambda d, x=x: arrow(d, x - 232, 315, x - 172, 315))
    def rule(d):
        text(d, W / 2, 530, "Counts only with BOTH:", 28, True)
        w1 = font(22, True).getlength("listed in MAINTAINERS.md") + 40
        w2 = font(22, True).getlength("write access") + 40
        x0 = W / 2 - (w1 + 60 + w2) / 2
        pill(d, x0 + w1 / 2, 580, "listed in MAINTAINERS.md", GREEN, 22)
        text(d, x0 + w1 + 30, 578, "+", 30, True)
        pill(d, x0 + w1 + 60 + w2 / 2, 580, "write access", PURPLE, 22)
    fr.layer(appear(t, 4.0), rule)
    caption(fr, t, "Nobody gets in quietly: the list is public and every change is in git history.")

def s_daily(fr, t, dur):
    heading(fr, t, "Every day: list and access are compared")
    def left(d):
        box(d, 330, 330, 400, 260, GREEN)
        text(d, 330, 240, "MAINTAINERS.md", 28, True, GREEN[1])
        text(d, 330, 300, "@dec16180", 26, mono=True)
        text(d, 330, 345, "@second-human", 26, mono=True)
    def right(d):
        box(d, 950, 330, 400, 260, PURPLE)
        text(d, 950, 240, "Write access (settings)", 28, True, PURPLE[1])
        text(d, 950, 300, "@dec16180", 26, mono=True)
        text(d, 950, 345, "@second-human", 26, mono=True)
    fr.layer(appear(t, 0.3), left)
    fr.layer(appear(t, 0.6), right)
    fr.layer(appear(t, 1.0), lambda d: text(d, 640, 330, "= ?", 48, True, MUTED))
    fr.layer(appear(t, 1.8), lambda d: text(d, 950, 390, "@new-human", 26, True, RED[1], mono=True))
    fr.layer(appear(t, 1.8), lambda d: text(d, 950, 425, "not on the list!", 20, True, RED[1]))
    fr.layer(appear(t, 2.8, 0.5), lambda d: pill(d, W / 2, 545, "⚠  Issue opened: “Maintainer list out of sync”", RED, 26))
    caption(fr, t, "A difference raises an alarm. Approvals from unlisted people never count anyway.")

def s_sim(fr, t, dur):
    heading(fr, t, "Tested in a simulation")
    fr.layer(appear(t, 0.4), lambda d: text(d, W / 2, 200, "33 pull request scenarios", 56, True))
    fr.layer(appear(t, 1.2), lambda d: (box(d, 430, 365, 360, 150, GREEN),
                                        text(d, 430, 340, "5", 64, True, GREEN[1]),
                                        text(d, 430, 400, "merged (legitimate)", 24, color=GREEN[1])))
    fr.layer(appear(t, 1.8), lambda d: (box(d, 850, 365, 360, 150, RED),
                                        text(d, 850, 340, "28", 64, True, RED[1]),
                                        text(d, 850, 400, "blocked", 24, color=RED[1])))
    fr.layer(appear(t, 2.3), lambda d: text(d, W / 2, 490, "+ 6 scenarios for the daily list comparison", 28, color=MUTED))
    fr.layer(appear(t, 2.9), lambda d: text(d, W / 2, 550, "✓  all behaved as intended", 34, True, GREEN[1]))
    caption(fr, t, "Every scenario was played through with the real check code.")

def s_end(fr, t, dur):
    fr.layer(appear(t, 0.2), lambda d: text(d, W / 2, 200, "One rule stays with the humans:", 34, True, MUTED))
    fr.layer(appear(t, 0.6), lambda d: text(d, W / 2, 260, "never let an AI agent use a maintainer's account.", 34, True, RED[1]))
    fr.layer(appear(t, 2.0), lambda d: text(d, W / 2, 420, "humanvalues", 64, True))
    fr.layer(appear(t, 2.4), lambda d: text(d, W / 2, 495, "AI agents ask.  Humans answer.", 38, color=MUTED))

# --- music: an original, procedurally generated background track ----------------------
def make_music(path, seconds, rate=22050):
    """Calm loop C - Am - F - G at 96 bpm: soft pad, plucked arpeggio, bass, gentle kick.
    Written to a mono 16-bit WAV. Entirely synthesized here, so no licensing questions."""
    import array, math, wave
    n = int(seconds * rate)
    buf = array.array("f", bytes(4 * n))
    beat = 60 / 96
    bar = 4 * beat
    chords = [  # pad voicing (Hz), bass root (Hz)
        ((261.63, 329.63, 392.00), 130.81),  # C
        ((220.00, 261.63, 329.63), 110.00),  # Am
        ((220.00, 261.63, 349.23), 87.31),   # F
        ((196.00, 246.94, 293.66), 98.00),   # G
    ]
    two_pi = 2 * math.pi

    def add(start, dur, fn):
        i0 = int(start * rate)
        for i in range(max(0, i0), min(n, i0 + int(dur * rate))):
            buf[i] += fn((i - i0) / rate)

    def pad(f, dur):
        def fn(t):
            env = min(1.0, t / 0.6) * min(1.0, (dur - t) / 0.8)
            return 0.05 * env * (math.sin(two_pi * f * t) + 0.6 * math.sin(two_pi * f * 1.004 * t)
                                 + 0.15 * math.sin(two_pi * 2 * f * t))
        return fn

    def pluck(f, vol):
        def fn(t):
            return vol * math.exp(-t * 6) * min(1.0, t / 0.005) * (
                math.sin(two_pi * f * t) + 0.3 * math.sin(two_pi * 2 * f * t) + 0.1 * math.sin(two_pi * 3 * f * t))
        return fn

    def bass(f):
        return lambda t: 0.16 * math.exp(-t * 2.2) * min(1.0, t / 0.01) * math.sin(two_pi * f * t)

    def kick(t):
        f = 50 + 70 * math.exp(-t * 30)
        return 0.22 * math.exp(-t * 14) * math.sin(two_pi * f * t)

    bars = int(seconds / bar) + 1
    for b in range(bars):
        tones, root = chords[b % 4]
        t0 = b * bar
        for f in tones:
            add(t0, bar + 0.6, pad(f, bar + 0.6))
        if b >= 1:                                   # arpeggio from bar 2
            pattern = [0, 1, 2, 1, 2, 1, 0, 1]
            for k, idx in enumerate(pattern):
                add(t0 + k * beat / 2, 0.9, pluck(tones[idx] * 2, 0.06 if k % 2 else 0.08))
        if b >= 2:                                   # bass from bar 3
            add(t0, 2 * beat, bass(root))
            add(t0 + 2 * beat, 2 * beat, bass(root))
        if 4 <= b < bars - 3:                        # soft kick in the middle part
            for k in (0, 2):
                add(t0 + k * beat, 0.4, kick)

    peak = max(abs(v) for v in buf) or 1.0
    fade_in, fade_out = 1.5 * rate, 3.5 * rate
    out = array.array("h", bytes(2 * n))
    for i in range(n):
        g = min(1.0, i / fade_in, (n - i) / fade_out)
        out[i] = int(32767 * 0.8 * g * buf[i] / peak)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
        w.writeframes(out.tobytes())


SCENES = [(4.5, s_title), (6, s_problem), (6.5, s_fork), (6, s_pr), (6.5, s_check1),
          (8, s_human), (7, s_check2), (6.5, s_merge), (9, s_blocked),
          (8.5, s_add_maintainer), (7, s_daily), (6.5, s_sim), (6, s_end)]
FADE = 0.35


def render(out, stills=None, music=True):
    import tempfile
    total = sum(d for d, _ in SCENES)
    tmpdir = tempfile.mkdtemp(prefix="explainer-")
    silent = os.path.join(tmpdir, "video.mp4") if music else out
    ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                           "-pix_fmt", "yuv420p", "-crf", "20", "-movflags", "+faststart", silent],
                          stdin=subprocess.PIPE)
    bg = Image.new("RGB", (W, H), BG)
    n = 0
    for si, (dur, scene) in enumerate(SCENES):
        frames = int(round(dur * FPS))
        for i in range(frames):
            t = i / FPS
            fr = Frame()
            scene(fr, t, dur)
            img = fr.img.convert("RGB")
            fade_in = 1.0 if si == 0 else t / FADE   # the video starts on the title, no fade
            fade = min(1.0, fade_in, (dur - t) / FADE)
            if fade < 1:
                img = Image.blend(bg, img, max(0.0, fade))
            ff.stdin.write(img.tobytes())
            if stills and i == int(frames * 0.85):
                img.save(os.path.join(stills, f"scene-{si + 1:02d}.png"))
            n += 1
    ff.stdin.close()
    if ff.wait() != 0:
        sys.exit("ffmpeg failed")
    if music:
        wav = os.path.join(tmpdir, "music.wav")
        make_music(wav, total)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", silent, "-i", wav, "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", out], check=True)
    import shutil
    shutil.rmtree(tmpdir, ignore_errors=True)
    print(f"wrote {out}: {n} frames, {total:.1f} s, music: {'yes' if music else 'no'}")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:]]
    stills = None
    if "--stills" in args:
        i = args.index("--stills"); stills = args[i + 1]; del args[i:i + 2]
        os.makedirs(stills, exist_ok=True)
    music = "--no-music" not in args
    args = [a for a in args if a != "--no-music"]
    here = os.path.dirname(os.path.abspath(__file__))
    render(args[0] if args else os.path.join(here, "explainer.mp4"), stills, music)

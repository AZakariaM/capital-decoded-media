# Pillow port of render_reel.js, for machines without Chromium (same look and same scene kinds).
# usage: python3 render_pil.py timeline.json frames_dir
# Kinds: hook, text, stamp, compare, type, list, grid, counter, cta, chat, desk, notify, win.
import json, math, re, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

TL = json.load(open(sys.argv[1])); OUT = sys.argv[2]
import os; os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1080, 1920, 30
BG = (11, 15, 26); FG = (244, 246, 251); LIME = (198, 244, 50); CARD = (21, 28, 46); CARDB = (42, 53, 80)
PINK = (255, 92, 138); BLUE = (47, 107, 255); INK = (22, 24, 29); GREY = (154, 160, 174)
COLORS = [(79, 124, 255), (198, 244, 50), (255, 92, 138), (0, 209, 178), (255, 176, 32), (155, 107, 255)]
FD = "/usr/share/fonts/opentype/inter/"
FONTS = {"black": FD + "Inter-Black.otf", "xb": FD + "Inter-ExtraBold.otf", "bold": FD + "Inter-Bold.otf",
         "semi": FD + "Inter-SemiBold.otf", "reg": FD + "Inter-Regular.otf",
         "mono": "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", "monob": "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"}
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
_fc = {}


def font(kind, sz):
    k = (kind, sz)
    if k not in _fc: _fc[k] = ImageFont.truetype(FONTS[kind], sz)
    return _fc[k]


def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3


def pop(u):
    if u <= 0: return 0
    if u < 0.12: return (u / 0.12) * 1.15
    return 1 + 0.15 * math.exp(-(u - 0.12) * 18) * math.cos((u - 0.12) * 40)


_ec = {}


def emoji(e, size):
    k = (e, size)
    if k in _ec: return _ec[k]
    f = ImageFont.truetype(EMOJI, 109)
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 10), e, font=f, embedded_color=True)
    bb = im.getbbox() or (0, 0, 1, 1); im = im.crop(bb)
    s = size / 128
    im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    _ec[k] = im; return im


def wrap(text, f, maxw):
    out = []
    for para in text.split("\n"):
        words = para.split(" "); line = ""
        for w in words:
            t = (line + " " + w).strip() if line else w
            if f.getlength(t) <= maxw or not line: line = t
            else: out.append(line); line = w
        out.append(line)
    return out


_tc = {}


def text_block(text, kind, sz, col, maxw=980, lh=1.15, align="center", shrink=True):
    """Wrapped text as an RGBA image. Shrinks the font until every word fits on its line."""
    k = (text, kind, sz, col, maxw, lh, align)
    if k in _tc: return _tc[k]
    while True:
        f = font(kind, sz); lines = wrap(text, f, maxw)
        if not shrink or sz <= 30 or all(f.getlength(l) <= maxw for l in lines): break
        sz -= 4
    asc, desc = f.getmetrics(); step = int(sz * lh)
    w = int(max(f.getlength(l) for l in lines)) + 8; h = step * (len(lines) - 1) + asc + desc + 8
    im = Image.new("RGBA", (max(w, 1), h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        x = 4 if align == "left" else (w - f.getlength(l)) / 2
        d.text((x, 4 + i * step), l, font=f, fill=col + (255,))
    _tc[k] = im; return im


def pill(txt, sz, padx, pady, bg=LIME, fg=BG, kind="black"):
    k = ("pill", txt, sz, padx, pady, bg, fg)
    if k in _tc: return _tc[k]
    f = font(kind, sz); b = f.getbbox(txt.upper()); w, h = int(b[2] - b[0] + 2 * padx), int(b[3] - b[1] + 2 * pady)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=bg + (255,))
    d.text((padx - b[0], pady - b[1]), txt.upper(), font=f, fill=fg + (255,))
    _tc[k] = im; return im


def paste(layer, im, cx, cy, s=1.0, rot=0, alpha=1.0, anchor="c"):
    if s <= 0.01 or alpha <= 0.01: return
    t = im if abs(s - 1) < 1e-3 else im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    if rot: t = t.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1: t = t.copy(); t.putalpha(t.getchannel("A").point(lambda a: int(a * alpha)))
    if anchor == "c": x, y = cx - t.width / 2, cy - t.height / 2
    elif anchor == "rb": x, y = cx - t.width, cy - t.height
    else: x, y = cx, cy
    layer.alpha_composite(t, (int(x), int(y)))


def card(w, h, fill=CARD, border=CARDB, r=28, bw=3):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), radius=r, fill=fill + (255,), outline=border + (255,), width=bw)
    return im


# ---------- background ----------
gridc = tuple(int(BG[i] + 0.06 * (LIME[i] - BG[i])) for i in range(3))
grid = Image.new("RGBA", (W + 180, H + 180), BG + (255,)); gd = ImageDraw.Draw(grid)
for x in range(0, W + 180, 90): gd.rectangle((x, 0, x + 1, H + 180), fill=gridc + (255,))
for y in range(0, H + 180, 90): gd.rectangle((0, y, W + 180, y + 1), fill=gridc + (255,))
glows = []
for c in COLORS:
    g = Image.new("RGBA", (1100, 1100), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((150, 150, 950, 950), fill=c + (95,))
    glows.append(g.filter(ImageFilter.GaussianBlur(120)))

SW, SH = 1080, 1300; STAGE_CY = 170 + 1180 / 2


def vstack(L, items, gap=0):
    """items: list of (img, scale, alpha, dy, rot). Centered vertically in the stage."""
    tot = sum(im.height for im, *_ in items) + gap * (len(items) - 1); y = (SH - tot) / 2
    for im, s, a, dy, rot in items:
        paste(L, im, SW / 2, y + im.height / 2 + dy, s, rot, a); y += im.height + gap


# ---------- chat ----------
def chat_bubble(text, who, maxw):
    """User (blue) or AI (white) bubble; `code` spans become dark code blocks."""
    padx, pady = 38, 30
    f = font("semi" if who == "user" else "reg", 50); fm = font("mono", 44)
    parts = re.split(r"(`[^`]*`?)", text)
    rows = []  # (kind, line)
    for p in parts:
        if not p: continue
        if p.startswith("`"):
            code = p.strip("`")
            for l in wrap(code, fm, maxw - 2 * padx - 56): rows.append(("code", l))
        else:
            for l in wrap(p.strip("\n"), f, maxw - 2 * padx):
                if l or rows: rows.append(("txt", l))
    while rows and rows[-1] == ("txt", ""): rows.pop()
    lh, clh = 70, 60
    hgt = 2 * pady; wid = 0; prev = None
    for k, l in rows:
        if k == "code":
            hgt += clh + (26 * 2 + 6 if prev != "code" else 0); wid = max(wid, fm.getlength(l) + 56)
        else:
            hgt += lh + (16 if prev == "code" else 0); wid = max(wid, f.getlength(l))
        prev = k
    if prev == "code": hgt += 26
    wid = int(min(maxw, wid + 2 * padx)) + 2; hgt = int(max(hgt, 110))
    im = Image.new("RGBA", (wid, hgt), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if who == "user":
        d.rounded_rectangle((0, 0, wid - 1, hgt - 1), radius=40, fill=BLUE + (255,))
        d.rectangle((wid - 40, hgt - 40, wid - 1, hgt - 1), fill=BLUE + (255,)); d.rounded_rectangle((wid - 40, hgt - 30, wid - 1, hgt - 1), radius=10, fill=BLUE + (255,))
        col = (255, 255, 255)
    else:
        d.rounded_rectangle((0, 0, wid - 1, hgt - 1), radius=40, fill=(255, 255, 255, 255), outline=(228, 230, 235, 255), width=2)
        col = INK
    y = pady; prev = None; i = 0
    while i < len(rows):
        k, l = rows[i]
        if k == "code":
            j = i
            while j < len(rows) and rows[j][0] == "code": j += 1
            y0 = y + 6; bh = (j - i) * clh + 52
            d.rounded_rectangle((padx, y0, wid - padx, y0 + bh), radius=18, fill=BG + (255,))
            for n in range(i, j): d.text((padx + 28, y0 + 26 + (n - i) * clh), rows[n][1], font=fm, fill=LIME + (255,))
            y = y0 + bh + 16; i = j; prev = "code"; continue
        d.text((padx, y + 6), l, font=f, fill=col + (255,)); y += lh; i += 1; prev = k
    return im


def stage_chat(s, u, t, d):
    L = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    PW, PH = 940, 1120
    ph = Image.new("RGBA", (PW, PH), (0, 0, 0, 0)); pd = ImageDraw.Draw(ph)
    pd.rounded_rectangle((0, 0, PW - 1, PH - 1), radius=48, fill=(31, 36, 48, 255))
    pd.rounded_rectangle((10, 10, PW - 11, PH - 11), radius=40, fill=(247, 247, 248, 255))
    pd.rectangle((10, 10 + 30, PW - 11, 130), fill=(255, 255, 255, 255)); pd.rounded_rectangle((10, 10, PW - 11, 130), radius=40, fill=(255, 255, 255, 255))
    pd.rectangle((10, 128, PW - 11, 130), fill=(228, 230, 235, 255))
    av = Image.new("RGBA", (64, 64)); ad = ImageDraw.Draw(av)
    for yy in range(64): ad.line((0, yy, 63, yy), fill=(int(79 + (155 - 79) * yy / 63), int(124 + (107 - 124) * yy / 63), 255, 255))
    mask = Image.new("L", (64, 64), 0); ImageDraw.Draw(mask).ellipse((0, 0, 63, 63), fill=255); av.putalpha(mask)
    ph.alpha_composite(av, (50, 38)); pd.text((136, 47), d.get("app", "AI Assistant"), font=font("xb", 38), fill=INK + (255,))
    # input bar
    iy = PH - 10 - 170
    pd.rectangle((10, iy, PW - 11, PH - 40), fill=(255, 255, 255, 255)); pd.rounded_rectangle((10, iy, PW - 11, PH - 11), radius=40, fill=(255, 255, 255, 255))
    pd.rectangle((10, iy, PW - 11, iy + 1), fill=(228, 230, 235, 255))
    bx0, bx1 = 38, PW - 10 - 28 - 96 - 20
    prompt = d.get("prompt", ""); fbx = font("reg", 42)
    sendSc = 1.0; msgs = []
    if d.get("phase") == "ask":
        p = ease(u / (s["dur"] * 0.7)); n = int(p * len(prompt)); sent = u > s["dur"] * 0.8
        if sent: boxtxt, boxcol = "Message", GREY
        else: boxtxt, boxcol = prompt[:n], INK
        if u > s["dur"] * 0.7 and not sent: sendSc = 1 + 0.15 * math.sin((u - s["dur"] * 0.7) * 30)
        if sent: msgs.append((chat_bubble(prompt, "user", 800), "r", pop(u - s["dur"] * 0.8)))
        lines = wrap(boxtxt, fbx, bx1 - bx0 - 60)[-3:]
    else:
        boxtxt, boxcol = "Message", GREY; lines = [boxtxt]
        msgs.append((chat_bubble(prompt, "user", 800), "r", 1))
        t0 = 0.35
        if u < t0: msgs.append(("dots", "l", 1))
        else:
            toks = re.split(r"(\s+)", d["answer"]); n = math.ceil(ease((u - t0) / (s["dur"] * 0.6)) * len(toks))
            part = "".join(toks[:n])
            if part.count("`") % 2: part += "`"
            msgs.append((chat_bubble(part, "ai", 840), "l", 1))
    bh = max(96, 40 + 55 * len(lines)); by0 = iy + (170 - bh) / 2
    pd.rounded_rectangle((bx0, by0, bx1, by0 + bh), radius=48, outline=(213, 216, 223, 255), width=2, fill=(255, 255, 255, 255))
    for i, l in enumerate(lines):
        pd.text((bx0 + 30, by0 + 20 + i * 55), l, font=fbx, fill=boxcol + (255,))
    if d.get("phase") == "ask" and not (u > s["dur"] * 0.8) and math.floor(t * 3) % 2:
        lx = bx0 + 30 + fbx.getlength(lines[-1]) + 4; ly = by0 + 20 + (len(lines) - 1) * 55
        pd.rectangle((lx, ly + 4, lx + 4, ly + 50), fill=BLUE + (255,))
    sb = Image.new("RGBA", (96, 96)); sd = ImageDraw.Draw(sb); sd.ellipse((0, 0, 95, 95), fill=BLUE + (255,))
    fa = font("black", 50); sd.text((48, 50), "↑", font=fa, fill=(255, 255, 255, 255), anchor="mm")
    paste(ph, sb, bx1 + 20 + 48, iy + 85, sendSc)
    # messages, bottom aligned above the input
    y = iy - 36
    for im, side, sc in reversed(msgs):
        if im == "dots":
            dw, dh = 200, 110; dim = Image.new("RGBA", (dw, dh)); dd = ImageDraw.Draw(dim)
            dd.rounded_rectangle((0, 0, dw - 1, dh - 1), radius=40, fill=(255, 255, 255, 255), outline=(228, 230, 235, 255), width=2)
            for k in range(3):
                cy = dh / 2 + math.sin(u * 14 - k) * 8; cx = 60 + k * 40
                dd.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), fill=GREY + (255,))
            im = dim
        y -= im.height
        if y < 140: break
        if side == "r": paste(ph, im, PW - 36, y + im.height, sc, anchor="rb")
        else: paste(ph, im, 36, y, 1, anchor="tl")
        y -= 28
    items = []
    if d.get("title"): items.append((pill(d["title"], 40, 30, 14), 1, 1, 0, 0))
    items.append((ph, 1, 1, 0, 0))
    vstack(L, items, gap=34)
    return L


# ---------- story (desk / notify / win) ----------
DEFCELLS = ["Region", "Sales", "West", "1,200", "East", "950", "West", "800", "West total", "#VALUE!"]


def desk_img(s, u, t, d):
    kind = s["kind"]; win = kind == "win"
    D = Image.new("RGBA", (960, 1000), (0, 0, 0, 0)); dd = ImageDraw.Draw(D)
    cells = d.get("cells") or DEFCELLS
    # monitor
    my = (1 - ease(u * 4)) * 80 if kind == "desk" else 0
    mon = Image.new("RGBA", (860, 560), (0, 0, 0, 0)); md = ImageDraw.Draw(mon)
    md.rounded_rectangle((0, 0, 859, 559), radius=28, fill=(31, 36, 48, 255))
    sx0, sy0, sx1, sy1 = 22, 22, 838, 538
    md.rounded_rectangle((sx0, sy0, sx1, sy1), radius=12, fill=(255, 255, 255, 255))
    rows = math.ceil(len(cells) / 2); cw0 = (sx1 - sx0) * 1.3 / 2.3; rh = (sy1 - sy0) / rows
    res_idx = d.get("cell", len(cells) - 1)
    popcell = None
    for k, c in enumerate(cells):
        r, col = divmod(k, 2)
        x0 = sx0 + (0 if col == 0 else cw0); x1 = sx0 + cw0 if col == 0 else sx1
        y0 = sy0 + r * rh; y1 = y0 + rh
        bad = c.startswith("#"); res = win and k == res_idx
        fill = (255, 255, 255); tc = INK; fk = "mono"
        if k < 2: fill = (232, 245, 233); fk = "monob"
        if bad and not win:
            fill = (255, 214, 223) if math.floor(t * 4) % 2 else (255, 255, 255); tc = (215, 38, 61); fk = "monob"
        txt = c
        if res:
            txt = d.get("value", "") if u > 0.25 else ""; fill = LIME; fk = "monob"
        md.rectangle((x0, y0, x1, y1), fill=fill + (255,), outline=(221, 225, 231, 255), width=1)
        if txt:
            sz = 44
            while font(fk, sz).getlength(txt) > (x1 - x0) - 24 and sz > 20: sz -= 2
            ci = text_block(txt, fk, sz, tc, maxw=2000, shrink=False)
            if res: popcell = (ci, (x0 + x1) / 2, (y0 + y1) / 2)
            else: paste(mon, ci, (x0 + x1) / 2, (y0 + y1) / 2)
    if popcell: paste(mon, popcell[0], popcell[1], popcell[2], pop(u - 0.25))
    D.alpha_composite(mon, (50, int(110 + my)))
    dd.rounded_rectangle((60, 700, 900, 740), radius=20, fill=(58, 46, 37, 255))
    # clock
    clk_col = LIME if win else (PINK if math.floor(t * 2) % 2 else FG)
    ct = text_block(d.get("time", "6:00 PM"), "black", 64, clk_col, maxw=2000, shrink=False)
    cb = card(ct.width + 56, ct.height + 24, r=24); cb.alpha_composite(ct, (28, 12))
    if kind != "notify": D.alpha_composite(cb, (960 - cb.width, 0))
    mood = ("🥳" if u > 0.4 else "😮") if win else d.get("mood", "😩")
    bob = math.sin(t * 5) * 8
    paste(D, emoji(mood, 240), 480, 750 + 125 + bob, pop(u) if win else 1)
    if kind == "desk":
        for k in range(2):
            yy = (u * 260 + k * 130) % 260
            paste(D, emoji("💧", 64), 560 + k * 50 + 32, 760 + yy + 32, 1, alpha=1 - yy / 260)
    if win and u > 0.4:
        for k, e in enumerate("🎉✨✨🎉"):
            yy = 960 - ease((u - 0.4) * 2) * (170 + (k % 2) * 70)
            paste(D, emoji(e, 90), [150, 310, 650, 810][k], yy, 1, rot=-u * 200 * (1 if k % 2 else -1))
    if kind == "notify":
        D = D.filter(ImageFilter.GaussianBlur(2))
        dark = Image.new("RGBA", D.size, (0, 0, 0, 0)); D2 = Image.blend(dark, D, 0.45)
        D2.putalpha(D.getchannel("A")); D = D2
        ny = (1 - ease(u * 5)) * -400; shk = math.sin(u * 90) * 14 if 0.2 < u < 0.6 else 0
        nw = 960 - 120
        ft = text_block(d.get("text", ""), "semi", 46, INK, maxw=nw - 80 - 110 - 28, lh=1.25, align="left")
        fr = text_block(d.get("from", "Boss"), "black", 40, INK, maxw=2000, shrink=False, align="left")
        nh = max(110, fr.height + 6 + ft.height) + 68
        N = card(nw, nh, fill=(252, 252, 253), border=(252, 252, 253), r=40)
        ic = card(110, 110, fill=PINK, border=PINK, r=26); paste(ic, emoji(d.get("icon", "💬"), 66), 55, 55)
        N.alpha_composite(ic, (40, (nh - 110) // 2))
        ty = (nh - (fr.height + 6 + ft.height)) // 2
        N.alpha_composite(fr, (40 + 110 + 28, ty)); N.alpha_composite(ft, (40 + 110 + 28, ty + fr.height + 6))
        D.alpha_composite(N, (int(60 + shk), int(40 + ny))) if 40 + ny > -nh else None
    return D


# ---------- other kinds ----------
def stage_for(s, u, t):
    d = s.get("data", {}); Wd = s["words"]; k = s["kind"]
    if k == "chat": return stage_chat(s, u, t, d)
    L = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    if k in ("desk", "notify", "win"):
        D = desk_img(s, u, t, d); paste(L, D, SW / 2, SH / 2); return L
    if k in ("hook", "text"):
        lines = d.get("lines", [s["say"]]); acc = 0; items = []
        if d.get("emoji"): items.append((emoji(d["emoji"], 190), pop(u), 1, 0, math.sin(t * 6) * 8))
        for i, ln in enumerate(lines):
            at = Wd[min(acc, len(Wd) - 1)]["t"]; acc += len(ln.split())
            col = LIME if (d.get("accent") or [False] * len(lines))[i] else FG
            p = pop(u - at)
            items.append((text_block(ln, "black", 132, col, maxw=980, lh=1.02), p, 1 if p > 0 else 0, (1 - ease((u - at) * 6)) * 60, 0))
        vstack(L, items, gap=6)
    elif k == "stamp":
        kk = min(u / 0.15, 1); sc = 3 - 2 * kk
        fs = min(300, int(1000 / (len(d["text"]) * 0.9)))
        im = text_block(d["text"], "black", fs, LIME, maxw=2000, shrink=False)
        items = [(im, sc, kk, 0, 6)]
        if d.get("sub"): items.append((pill(d["sub"], 54, 34, 16), pop(u - 0.35), 1, 0, 0))
        vstack(L, items, gap=60)
    elif k == "compare":
        half = s["dur"] * 0.45; items = []
        for lab, txt, col, at0 in ((d.get("badLabel", "Before"), d["bad"], PINK, 0), (d.get("goodLabel", "After"), d["good"], LIME, half)):
            full = text_block(txt, "mono", 42, FG, maxw=820, lh=1.35, align="left")
            tag = pill(lab, 40, 30, 14, bg=col)
            c = card(900, 36 + tag.height + 24 + full.height + 36, border=col)
            c.alpha_composite(tag, (40, 36))
            n = int(ease((u - at0) * 1.2) * len(txt))
            if n > 0: c.alpha_composite(text_block(txt[:n], "mono", 42, FG, maxw=820, lh=1.35, align="left", shrink=False), (40, 36 + tag.height + 24))
            p = pop(u - at0); items.append((c, p, 1 if u >= at0 else 0, 0, 0))
        vstack(L, items, gap=40)
    elif k == "type":
        txt = d["text"]; n = int(ease(u / (s["dur"] * 0.85)) * len(txt))
        body = text_block(txt[:n] if n else " ", "mono", 46, FG, maxw=852, lh=1.4, align="left", shrink=False)
        c = card(940, max(420, body.height + 88)); c.alpha_composite(body, (44, 44))
        if math.floor(t * 3) % 2:
            last = (txt[:n].split("\n") or [""])[-1]; f = font("mono", 46)
            ln = len(wrap(txt[:n], f, 852)) - 1 if n else 0
            cx = 44 + 4 + f.getlength(wrap(txt[:n], f, 852)[-1] if n else ""); cy = 44 + 4 + ln * int(46 * 1.4)
            ImageDraw.Draw(c).rectangle((cx + 2, cy + 4, cx + 26, cy + 56), fill=LIME + (255,))
        items = []
        if d.get("title"): items.append((pill(d["title"], 40, 30, 14), pop(u), 1, 0, 0))
        items.append((c, 1, 1, 0, 0)); vstack(L, items, gap=40)
    elif k == "list":
        it = d["items"]; n = len(it)
        at = (lambda j: Wd[min(d["at"][j], len(Wd) - 1)]["t"]) if d.get("at") else (lambda j: j * s["dur"] / n)
        act = 0
        for j in range(n):
            if u >= at(j): act = j
        items = []
        for j, x in enumerate(it):
            on = u >= at(j); a = j == act
            w, h = (900, 240) if a else (780, 150)
            c = card(w, h, fill=(27, 38, 64) if a else CARD, border=LIME if a else CARDB)
            e = emoji(x["e"], 130 if a else 80); c.alpha_composite(e, (40, (h - e.height) // 2))
            tl = text_block(x["l"], "black", 78 if a else 50, FG, maxw=w - 80 - e.width - 34, align="left")
            c.alpha_composite(tl, (40 + e.width + 34, (h - tl.height) // 2))
            items.append((c, pop(u - at(j)) if on else 0, (1 if a else .45) if on else 0, 0, 0))
        vstack(L, items, gap=28)
    elif k == "counter":
        v = round(d["from"] + (d["to"] - d["from"]) * ease(u / (s["dur"] * 0.8)))
        im = text_block(f'{d.get("prefix", "")}{v:,}{d.get("suffix", "")}', "black", 230, LIME, maxw=1000)
        vstack(L, [(im, pop(u), 1, 0, 0), (text_block(d["label"], "black", 80, FG), pop(u - 0.3), 1, 0, 0)], gap=20)
    elif k == "cta":
        im = text_block(d["text"], "black", 104, FG, maxw=980, lh=1.02)
        b = pill(d.get("button", "Follow"), 70, 70, 26)
        vstack(L, [(im, pop(u), 1, 0, 0), (b, pop(u - 0.3) * (1 + 0.06 * math.sin(u * 10)), 1, 0, 0),
                   (emoji("👆", 130), 1, 1, math.sin(u * 8) * 20, 0)], gap=55)
    return L


def render(t):
    T = TL["total"]; sl = TL["scenes"]
    i = next((j for j, s in enumerate(sl) if t < s["start"] + s["dur"]), len(sl) - 1)
    s = sl[i]; u = t - s["start"]
    ox, oy = int((t * 40) % 90), int((t * 25) % 90)
    fr = grid.crop((ox, oy, ox + W, oy + H)).copy()
    fr.alpha_composite(glows[i % len(glows)], (int(-160 - 150 + math.sin(t * 0.9) * 120), int(200 - 150 + math.cos(t * 0.7) * 160)))
    beat = math.exp(-((t % 0.6) * 14)) * 0.012
    chat = s["kind"] == "chat"
    cam = 1 + 0.02 * u / s["dur"] if chat else 1 + 0.10 * math.exp(-u * 9) + 0.025 * u / s["dur"] + beat
    shake = math.sin(u * 120) * 10 * (1 - u / 0.18) if (not chat and u < 0.18) else 0
    paste(fr, stage_for(s, u, t), W / 2 + shake, STAGE_CY, cam)
    # karaoke captions: window of 4 words
    Wd = s["words"]; cur = next((j for j, w in enumerate(Wd) if u < w["t"] + w["d"]), len(Wd) - 1)
    a0 = (cur // 4) * 4; seg = Wd[a0:a0 + 4]; f = font("black", 74); imgs = []
    for j, w in enumerate(seg):
        jj = a0 + j; on = jj == cur; done = u >= w["t"]
        col = LIME if on else (FG if done else (100, 104, 114))
        txt = w["w"].upper(); b = f.getbbox(txt)
        im = Image.new("RGBA", (int(b[2] - b[0] + 16), 110), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
        dd.text((8 - b[0], 14), txt, font=f, fill=(0, 0, 0, 115)); dd.text((8 - b[0], 8), txt, font=f, fill=col + (255,))
        imgs.append((im, 1.12 if on else 1.0))
    rows, row, rw = [], [], 0
    for im, sc in imgs:
        wv = im.width * sc + 36
        if row and rw + wv > 960: rows.append(row); row, rw = [], 0
        row.append((im, sc)); rw += wv
    if row: rows.append(row)
    y = 1420 + 44
    for row in rows:
        rw = sum(im.width * sc + 36 for im, sc in row) - 36; x = (W - rw) / 2
        for im, sc in row:
            paste(fr, im, x + im.width * sc / 2, y, sc); x += im.width * sc + 36
        y += 92
    ImageDraw.Draw(fr).rectangle((0, 0, int(W * t / T), 13), fill=LIME + (255,))
    return fr.convert("RGB")


if __name__ == "__main__":
    only = [float(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else None
    if only:
        for t in only: render(t).save(f"{OUT}/t{t:06.2f}.jpg", quality=88)
    else:
        N = math.ceil(TL["total"] * FPS)
        for f in range(N): render(f / FPS).save(f"{OUT}/f{f:05d}.jpg", quality=88)
        print("frames", N)

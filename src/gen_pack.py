#!/usr/bin/env python3
"""JP+ Missing Pack sprite generator v3 (original artwork).
Pixel craft modelled on JP+ technique (studied from JP+ E235/E233 sheets):
 same standard template boxes, but with 3-tone shading, framed windows,
 door seams, roof AC vents, bogie wheels, wipers, light clusters and
 perspective diagonals. Per-series colours/faces from reference photos."""
from PIL import Image, ImageDraw
import sys, os
sys.path.insert(0, os.path.expanduser("~/workspace/e131-newgrf/.venv/lib/python3.12/site-packages"))
from nml import palette as nmlpal
_raw = nmlpal.palette_data[0]
PAL = [(_raw[i*3], _raw[i*3+1], _raw[i*3+2]) for i in range(256)]
_cache = {}
def nearest(rgb):
    if rgb in _cache: return _cache[rgb]
    best, bi = 1e18, 1
    for i in range(1, 224):
        if 198 <= i <= 205: continue
        r, g, b = PAL[i]
        dd = (r-rgb[0])**2 + (g-rgb[1])**2 + (b-rgb[2])**2
        if dd < best: best, bi = dd, i
    _cache[rgb] = bi
    return bi

def shade(rgb, f):
    return nearest(tuple(max(0, min(255, int(c * f))) for c in rgb))

WIN = (24, 34, 44); WINTOP = (96, 124, 138)
BLACK = nearest((10, 10, 12)); UNDER = nearest((26, 26, 30))
AC = nearest((150, 153, 157)); ACD = nearest((110, 112, 116))
PANTO = nearest((48, 48, 54)); LAMP = nearest((255, 246, 196)); RED = nearest((208, 30, 30))
GREYLO = nearest((104, 108, 114))

def sheet():
    img = Image.new("P", (178, 32), 0)
    img.putpalette([v for rgb in PAL for v in rgb])
    return img

def win_rect(d, x0, y0, x1, y1, S):
    wc = nearest(S.get("win_color", WIN))
    d.rectangle([x0, y0, x1, y1], fill=wc)
    d.line([x0, y0, x1, y0], fill=nearest(WINTOP))  # glass top highlight

def bogies(d, x, y):
    for bx in (x + 2, x + 25):
        d.rectangle([bx, y + 13, bx + 5, y + 15], fill=BLACK)
        d.point([(bx + 1, y + 15), (bx + 4, y + 15)], fill=GREYLO)
    d.rectangle([x + 10, y + 13, x + 21, y + 14], fill=UNDER)
    d.line([x + 12, y + 14, x + 19, y + 14], fill=GREYLO)

def side(d, x, y, S, cab=None, panto=False):
    # JP+ geometry: visible content occupies crop rows 5..16 (12 px tall)
    body_rgb = S["body"]; body = nearest(body_rgb)
    hi = shade(body_rgb, 1.13); lo = shade(body_rgb, 0.78); dk = shade(body_rgb, 0.6)
    c1 = nearest(S["c1"]); c2 = nearest(S.get("c2", S["c1"]))
    doors = S["door_pos"]
    roofc = nearest(S.get("roof", (198, 201, 205)))
    # roof band + AC (rows 5-6)
    d.rectangle([x + 2, y + 5, x + 29, y + 6], fill=roofc)
    for ax in (x + 6, x + 20):
        d.rectangle([ax, y + 5, ax + 6, y + 6], fill=AC)
        d.line([ax + 1, y + 6, ax + 5, y + 6], fill=ACD)
    # body rows 6..14
    d.rectangle([x, y + 6, x + 31, y + 6], fill=hi)
    d.rectangle([x, y + 7, x + 31, y + 12], fill=body)
    d.rectangle([x, y + 13, x + 31, y + 13], fill=lo)
    d.rectangle([x, y + 14, x + 31, y + 14], fill=dk)
    if S.get("upper_band"):
        d.rectangle([x, y + 6, x + 31, y + 6], fill=c1)
        d.rectangle([x, y + 7, x + 31, y + 7], fill=c2)
    if S.get("winpanel"):
        d.rectangle([x, y + 7, x + 31, y + 11], fill=nearest(S["winpanel"]))
    # windows rows 8..10
    if S.get("slit"):
        for sx_ in range(4, 30, 4):
            win_rect(d, x + sx_, y + 8, x + sx_ + 1, y + 10, S)
    elif S.get("winband"):
        win_rect(d, x + 1, y + 8, x + 30, y + 10, S)
        for px_ in (10, 20):
            d.line([x + px_, y + 8, x + px_, y + 10], fill=lo)
    else:
        prev = 0
        for dx in doors:
            if dx - prev >= 5: win_rect(d, x + prev + 1, y + 8, x + dx - 1, y + 10, S)
            prev = dx + 3
        if 32 - prev >= 5: win_rect(d, x + prev + 1, y + 8, x + 31, y + 10, S)
        if cab == "R": win_rect(d, x + 29, y + 8, x + 30, y + 10, S)
        if cab == "L": win_rect(d, x + 1, y + 8, x + 2, y + 10, S)
    # waist band (mapped +1 from legacy band_y)
    by = S.get("band_y")
    if by is not None:
        by = by + 1
        if S.get("band_top"): d.rectangle([x, y + by - 1, x + 31, y + by - 1], fill=nearest(S["band_top"]))
        d.rectangle([x, y + by, x + 31, y + by], fill=c1)
        if S.get("band2"): d.rectangle([x, y + by + 1, x + 31, y + by + 1], fill=c2)
        if S.get("band3"): d.rectangle([x, y + by + 2, x + 31, y + by + 2], fill=c1)
    # doors rows 6..14
    doorc = nearest(S.get("door_color", S.get("body_hi", S["body"])))
    doorlo = shade(S.get("door_color", S.get("body_hi", S["body"])), 0.8)
    for dx in doors:
        d.rectangle([x + dx, y + 6, x + dx + 2, y + 14], fill=doorc)
        d.line([x + dx, y + 6, x + dx, y + 14], fill=doorlo)
        d.line([x + dx + 2, y + 6, x + dx + 2, y + 14], fill=doorlo)
        win_rect(d, x + dx, y + 8, x + dx + 2, y + 10, S)
        d.line([x + dx + 1, y + 11, x + dx + 1, y + 14], fill=doorlo)
        if S.get("upper_band"):
            d.rectangle([x + dx, y + 6, x + dx + 2, y + 6], fill=c1)
            d.rectangle([x + dx, y + 7, x + dx + 2, y + 7], fill=c2)
        if by is not None:
            d.rectangle([x + dx, y + by, x + dx + 2, y + by], fill=c1)
    if panto:
        px = x + 19
        d.line([px - 3, y + 5, px, y + 3], fill=PANTO)
        d.line([px, y + 3, px + 3, y + 5], fill=PANTO)
        d.line([px - 2, y + 4, px + 2, y + 4], fill=PANTO)
    if S.get("nose_side") and cab:
        nc = nearest(S["nose_side"])
        nx0, nx1 = (x + 23, x + 31) if cab == "R" else (x, x + 8)
        d.rectangle([nx0, y + 6, nx1, y + 14], fill=nc)
        win_rect(d, nx0 + 2, y + 8, nx1 - 2, y + 10, S)
    # underframe rows 15..16
    for bx in (x + 2, x + 25):
        d.rectangle([bx, y + 15, bx + 5, y + 16], fill=BLACK)
        d.point([(bx + 1, y + 16), (bx + 4, y + 16)], fill=GREYLO)
    d.rectangle([x + 10, y + 15, x + 21, y + 16], fill=UNDER)

def front(d, x, y, S, gangway=True):
    body_rgb = S["body"]; body = nearest(body_rgb)
    hi = shade(body_rgb, 1.13); lo = shade(body_rgb, 0.78)
    c1 = nearest(S["c1"]); fs = S.get("face_style", "stripe")
    def shield(x0, y0, x1, y1):
        win_rect(d, x0, y0, x1, y1, S)
        d.line([x0 + 1, y1, x1 - 2, y0 + 1], fill=nearest((52, 62, 70)))  # wiper slant
    if fs == "mask":
        face = nearest(S.get("face", (18, 18, 22)))
        d.rectangle([x, y + 1, x + 7, y + 18], fill=face)
        if S.get("mask_top"): d.rectangle([x, y + 1, x + 7, y + 2], fill=nearest(S["mask_top"]))
        shield(x + 1, y + 3, x + 6, y + 8)
        d.point([(x + 1, y + 2), (x + 6, y + 2)], fill=LAMP)
        d.rectangle([x, y + 13, x + 7, y + 14], fill=c1)
        d.rectangle([x, y + 19, x + 7, y + 20], fill=body)
    elif fs == "commuter":
        frame = nearest(S.get("frame", S["body"]))
        d.rectangle([x, y + 1, x + 7, y + 20], fill=frame)
        d.rectangle([x + 1, y + 2, x + 6, y + 19], fill=BLACK)
        shield(x + 1, y + 3, x + 2, y + 9); shield(x + 5, y + 3, x + 6, y + 9)
        d.rectangle([x + 3, y + 2, x + 4, y + 3], fill=nearest((28, 38, 88)))
        d.point([(x + 3, y + 2), (x + 4, y + 2)], fill=LAMP)
        d.point([(x + 1, y + 2), (x + 6, y + 2)], fill=LAMP)
        d.point([(x + 1, y + 10), (x + 6, y + 10)], fill=RED)
        if gangway:
            win_rect(d, x + 3, y + 5, x + 4, y + 8, S)
            d.line([x + 3, y + 4, x + 3, y + 17], fill=GREYLO); d.line([x + 4, y + 4, x + 4, y + 17], fill=GREYLO)
        if S.get("dots"):
            dcols = S["dots"] if isinstance(S["dots"], list) else [S["dots"]] * 3
            for gx in (x + 1, x + 5):
                for r in range(3):
                    dc = nearest(dcols[r])
                    d.point([(gx, y + 13 + r * 2), (gx + 1, y + 13 + r * 2), (gx, y + 14 + r * 2), (gx + 1, y + 14 + r * 2)], fill=dc)
    elif fs == "e501face":
        d.rectangle([x, y + 1, x + 7, y + 20], fill=nearest((246, 246, 246)))
        d.rectangle([x + 1, y + 2, x + 6, y + 11], fill=BLACK)
        shield(x + 1, y + 3, x + 6, y + 9)
        d.rectangle([x + 1, y + 12, x + 6, y + 13], fill=c1)
        d.point([(x + 1, y + 15), (x + 2, y + 15), (x + 5, y + 15), (x + 6, y + 15)], fill=LAMP)
        d.point([(x + 1, y + 16), (x + 2, y + 16), (x + 5, y + 16), (x + 6, y + 16)], fill=LAMP)
        d.rectangle([x + 1, y + 18, x + 6, y + 19], fill=BLACK)
    elif fs == "k283face":
        d.rectangle([x, y + 1, x + 7, y + 20], fill=nearest(S.get("face", (30, 84, 196))))
        d.rectangle([x + 1, y + 2, x + 6, y + 6], fill=BLACK)
        shield(x + 1, y + 2, x + 6, y + 5)
        d.rectangle([x + 3, y + 3, x + 4, y + 17], fill=nearest((96, 150, 235)))
        win_rect(d, x + 3, y + 5, x + 4, y + 8, S)
        d.point([(x + 1, y + 8), (x + 6, y + 8)], fill=LAMP)
        d.rectangle([x + 2, y + 18, x + 5, y + 19], fill=BLACK)
    elif fs == "saphirface":
        d.rectangle([x, y + 1, x + 7, y + 20], fill=nearest(S.get("face", (24, 48, 104))))
        d.polygon([(x + 3, y + 1), (x + 4, y + 1), (x + 5, y + 10), (x + 4, y + 20), (x + 3, y + 20), (x + 2, y + 10)], fill=nearest((246, 246, 246)))
        shield(x + 1, y + 3, x + 6, y + 7)
        d.point([(x + 1, y + 16), (x + 2, y + 16), (x + 5, y + 16), (x + 6, y + 16)], fill=LAMP)
    elif fs == "kyushuface":
        d.rectangle([x, y + 1, x + 7, y + 20], fill=nearest((198, 44, 54)))
        d.rectangle([x + 1, y + 2, x + 6, y + 19], fill=body)
        shield(x + 1, y + 3, x + 2, y + 9); shield(x + 5, y + 3, x + 6, y + 9)
        d.rectangle([x + 3, y + 3, x + 4, y + 17], fill=nearest((198, 44, 54)))
        win_rect(d, x + 3, y + 5, x + 4, y + 8, S)
        d.point([(x + 1, y + 12), (x + 2, y + 12), (x + 1, y + 13), (x + 2, y + 13)], fill=LAMP)
        d.point([(x + 5, y + 12), (x + 6, y + 12), (x + 5, y + 13), (x + 6, y + 13)], fill=LAMP)
        d.rectangle([x + 1, y + 18, x + 2, y + 19], fill=nearest((198, 44, 54)))
        d.rectangle([x + 5, y + 18, x + 6, y + 19], fill=nearest((198, 44, 54)))
    elif fs == "885face":
        d.rectangle([x, y + 1, x + 7, y + 20], fill=nearest((246, 246, 246)))
        shield(x + 1, y + 3, x + 6, y + 8)
        d.rectangle([x + 1, y + 9, x + 6, y + 9], fill=nearest((60, 60, 190)))
        d.point([(x + 1, y + 11), (x + 2, y + 11), (x + 5, y + 11), (x + 6, y + 11)], fill=LAMP)
        d.rectangle([x, y + 18, x + 7, y + 18], fill=c1)
    elif fs == "slope":
        face = nearest(S.get("face", S["body"]))
        d.polygon([(x + 1, y + 1), (x + 6, y + 1), (x + 7, y + 8), (x + 7, y + 20), (x, y + 20), (x, y + 8)], fill=face)
        sh = 9 if S.get("shield_tall") else 7
        shield(x + 1, y + 3, x + 6, y + sh)
        d.rectangle([x, y + 12, x + 7, y + 13], fill=c1)
        d.point([(x + 1, y + 10), (x + 6, y + 10)], fill=RED)
        d.point([(x + 1, y + 15), (x + 2, y + 15), (x + 5, y + 15), (x + 6, y + 15)], fill=LAMP)
    else:  # stripe
        face = nearest(S.get("face", S["body"]))
        d.rectangle([x, y + 1, x + 7, y + 20], fill=face)
        d.rectangle([x, y + 1, x + 7, y + 2], fill=hi)
        shield(x + 1, y + 3, x + 6, y + 8)
        d.point([(x + 1, y + 2), (x + 6, y + 2)], fill=LAMP)
        d.rectangle([x, y + 12, x + 7, y + 13], fill=c1)
        if S.get("band2"): d.rectangle([x, y + 14, x + 7, y + 14], fill=nearest(S.get("c2", S["c1"])))
        d.point([(x + 1, y + 10), (x + 6, y + 10)], fill=RED)
        if gangway:
            d.line([x + 3, y + 3, x + 3, y + 19], fill=GREYLO); d.line([x + 4, y + 3, x + 4, y + 19], fill=GREYLO)
            win_rect(d, x + 3, y + 4, x + 4, y + 7, S)
    # skirt + coupler
    d.rectangle([x + 2, y + 20, x + 5, y + 21], fill=BLACK)
    d.polygon([(x + 2, y + 21), (x + 5, y + 21), (x + 4, y + 23), (x + 3, y + 23)], fill=UNDER)
    d.point([(x + 3, y + 22), (x + 4, y + 22)], fill=GREYLO)

def diag(d, x, y, S, dirn, panto=False):
    body_rgb = S["body"]; body = nearest(body_rgb); hi = shade(body_rgb, 1.13); lo = shade(body_rgb, 0.78)
    c1 = nearest(S["c1"])
    face = nearest(S.get("face", S["body"])) if S.get("face_style") != "mask" else nearest(S.get("face", (18, 18, 22)))
    if S.get("face_style") == "commuter": face = nearest(S.get("frame", S["body"]))
    by = S.get("band_y")
    if dirn == "R":
        d.polygon([(x + 1, y + 6), (x + 14, y + 3), (x + 14, y + 13), (x + 1, y + 15)], fill=body)
        d.line([x + 1, y + 6, x + 14, y + 3], fill=hi)
        d.polygon([(x + 14, y + 3), (x + 20, y + 5), (x + 20, y + 14), (x + 14, y + 13)], fill=face)
        d.polygon([(x + 15, y + 5), (x + 19, y + 6), (x + 19, y + 10), (x + 15, y + 9)], fill=nearest(S.get("win_color", WIN)))
        d.point([(x + 16, y + 6)], fill=LAMP)
        # receding windows: 3 shrinking quads
        for i, wx in enumerate((2, 6, 10)):
            hh = 3 - (i > 1)
            d.polygon([(x + wx, y + 8 - i), (x + wx + 3, y + 7 - i), (x + wx + 3, y + 7 - i + hh), (x + wx, y + 8 - i + hh)], fill=nearest(S.get("win_color", WIN)))
        if by is not None: d.line([x + 2, y + by - 3, x + 13, y + by - 4], fill=c1)
        d.rectangle([x + 5, y + 2, x + 9, y + 3], fill=AC)
        if panto: d.line([x + 10, y + 4, x + 12, y + 1], fill=PANTO)
        d.polygon([(x + 15, y + 14), (x + 20, y + 14), (x + 19, y + 16), (x + 16, y + 16)], fill=BLACK)
    else:
        d.polygon([(x + 7, y + 3), (x + 20, y + 6), (x + 20, y + 15), (x + 7, y + 13)], fill=body)
        d.line([x + 7, y + 3, x + 20, y + 6], fill=hi)
        d.polygon([(x + 1, y + 5), (x + 7, y + 3), (x + 7, y + 13), (x + 1, y + 14)], fill=face)
        d.polygon([(x + 2, y + 6), (x + 6, y + 5), (x + 6, y + 9), (x + 2, y + 10)], fill=nearest(S.get("win_color", WIN)))
        d.point([(x + 3, y + 6)], fill=LAMP)
        for i, wx in enumerate((9, 13, 17)):
            hh = 3 - (i < 1)
            d.polygon([(x + wx, y + 5 + i // 2 + 1), (x + wx + 2, y + 6 + i // 2 + 1), (x + wx + 2, y + 6 + i // 2 + 1 + hh), (x + wx, y + 5 + i // 2 + 1 + hh)], fill=nearest(S.get("win_color", WIN)))
        if by is not None: d.line([x + 8, y + by - 4, x + 19, y + by - 3], fill=c1)
        d.rectangle([x + 11, y + 2, x + 15, y + 3], fill=AC)
        if panto: d.line([x + 9, y + 1, x + 11, y + 4], fill=PANTO)
        d.polygon([(x + 1, y + 14), (x + 6, y + 14), (x + 5, y + 16), (x + 2, y + 16)], fill=BLACK)
    d.rectangle([x + 3, y + 15, x + 6, y + 16], fill=BLACK)
    d.rectangle([x + 14, y + 15, x + 17, y + 16], fill=BLACK)

def car_sheet(S, kind):
    img = sheet(); d = ImageDraw.Draw(img)
    cab = kind in ("cabmotor", "cabtrailer"); panto = kind in ("cabmotor", "midmotor")
    y = 1
    front(d, 1, y, S, gangway=S.get("gangway", True))
    diag(d, 10, y + 2, S, "R", panto=panto); side(d, 33, y, S, cab=("R" if cab else None), panto=panto)
    diag(d, 66, y + 2, S, "L", panto=panto)
    for (sx, w, h) in [(1, 8, 24), (10, 22, 20), (33, 32, 16), (66, 22, 20)]:
        reg = img.crop((sx, y, sx + w, y + h)).transpose(Image.FLIP_LEFT_RIGHT)
        img.paste(reg, (sx + 88, y))
    return img

def loco_sheet(S):
    img = sheet(); d = ImageDraw.Draw(img)
    body_rgb = S["body"]; body = nearest(body_rgb); hi = shade(body_rgb, 1.13)
    accent = nearest(S["c1"]); roofc = nearest(S.get("roof", (90, 92, 96))); y = 1
    d.rectangle([1, y + 3, 8, y + 20], fill=body)
    d.rectangle([1, y + 3, 8, y + 4], fill=roofc)
    win_rect(d, 2, y + 6, 3, y + 10, S); win_rect(d, 6, y + 6, 7, y + 10, S)
    d.point([(2, y + 5), (7, y + 5)], fill=LAMP)
    d.rectangle([1, y + 15, 8, y + 16], fill=accent)
    d.rectangle([2, y + 20, 7, y + 22], fill=BLACK)
    # side
    d.rectangle([33, y + 8, 64, y + 16], fill=body)
    d.rectangle([33, y + 8, 64, y + 8], fill=hi)
    d.rectangle([33, y + 9, 64, y + 9], fill=roofc)
    if S.get("lower"): d.rectangle([33, y + 13, 64, y + 16], fill=nearest(S["lower"]))
    d.rectangle([33, y + 14, 64, y + 14], fill=accent)
    if S.get("stack"): d.rectangle([46, y + 4, 49, y + 8], fill=nearest((205, 205, 210)))
    if S.get("grilles"):
        for gx_ in (35, 40): d.rectangle([gx_, y + 10, gx_ + 3, y + 15], fill=BLACK)
    for vx in (56, 60):
        d.line([vx, y + 11, vx, y + 13], fill=GREYLO)
    d.rectangle([50, y + 5, 58, y + 16], fill=hi)
    d.rectangle([50, y + 5, 58, y + 6], fill=roofc)
    win_rect(d, 51, y + 8, 57, y + 11, S)
    if S.get("deck"): d.rectangle([33, y + 16, 64, y + 16], fill=nearest(S["deck"]))
    d.rectangle([33, y + 17, 64, y + 18], fill=nearest(S.get("skirt", (10, 10, 12))))
    d.point([(36, y + 18), (39, y + 18), (58, y + 18), (61, y + 18)], fill=GREYLO)
    # diag
    d.polygon([(10, y + 9), (22, y + 7), (22, y + 16), (10, y + 17)], fill=body)
    d.rectangle([23, y + 5, 29, y + 16], fill=hi); win_rect(d, 24, y + 7, 28, y + 10, S)
    d.line([10, y + 13, 22, y + 12], fill=accent)
    d.rectangle([10, y + 16, 29, y + 17], fill=BLACK)
    for (sx, w, h) in [(1, 8, 24), (10, 22, 20)]:
        reg = img.crop((sx, y, sx + w, y + h)).transpose(Image.FLIP_LEFT_RIGHT)
        img.paste(reg, (sx + 88, y))
    reg = img.crop((10, y, 32, y + 20)).transpose(Image.FLIP_LEFT_RIGHT); img.paste(reg, (66, y))
    reg = img.crop((33, y, 65, y + 16)).transpose(Image.FLIP_LEFT_RIGHT); img.paste(reg, (121, y))
    return img

def purchase(S, out):
    img = Image.new("P", (60, 20), 0); img.putpalette([v for rgb in PAL for v in rgb])
    d = ImageDraw.Draw(img)
    body = nearest(S["body"]); c1 = nearest(S["c1"]); c2 = nearest(S.get("c2", S["c1"]))
    d.rectangle([1, 3, 53, 11], fill=body)
    d.rectangle([1, 3, 53, 3], fill=shade(S["body"], 1.13))
    if S.get("winband") or S.get("slit"): win_rect(d, 2, 5, 52, 7, S)
    else:
        for (a, b) in [(10, 13), (21, 25), (33, 37), (45, 50)]: win_rect(d, a, 5, b, 7, S)
    for dx in S.get("door_pos", [4, 15, 27, 39]):
        dxp = dx + 3
        if dxp < 52: d.rectangle([dxp, 3, dxp + 3, 11], fill=shade(S.get("door_color", S["body"]), 1.05))
    d.rectangle([1, 9, 53, 9], fill=c1)
    if S.get("band2"): d.rectangle([1, 10, 53, 10], fill=c2)
    d.rectangle([4, 12, 10, 13], fill=BLACK); d.rectangle([43, 12, 49, 13], fill=BLACK)
    img.save(out)

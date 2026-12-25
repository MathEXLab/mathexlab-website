#!/usr/bin/env python3
"""Pictures of the research areas on the home page, made as one set.

For each area this writes the picture in three shapes (see ".areas" in static/css/custom.css):

  name.jpg        1200 x 760   plates in rows of three or two, and phones
  name-wide.jpg   1500 x 600   one plate in a row, on small tablets
  name-band.jpg   1840 x 552   a single plate across a whole row (no layout uses it at present)

In every file the picture is fitted to the canvas and centred, recoloured into the two colours
of the site (warm colours to the lab orange, cool colours to the lab blue), and lettered in
Libre Franklin Medium. The letter sizes (46, 36 and 32 px) are chosen so that the letters come
out at the same size on the page in all three shapes.

Usage:
  python3 make_area_pictures.py --src sources --font LibreFranklin-Medium.ttf --out ../../static/images/areas

Needs Pillow, numpy, scipy and matplotlib (matplotlib only sets the equation of the
Explainable AI picture).
"""
import argparse, io, math, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
from scipy.spatial import ConvexHull

SHAPES = {'': (1200, 760, 46), '-wide': (1500, 600, 36), '-band': (1840, 552, 32)}
INK, GREY, ORANGE, BLUE = (20, 24, 29), (84, 91, 99), (240, 108, 33), (28, 2, 195)
TINT = {'o': ((253, 233, 220), ORANGE), 'b': ((226, 224, 247), BLUE), 'g': ((236, 238, 241), GREY)}

ap = argparse.ArgumentParser()
ap.add_argument('--src', required=True); ap.add_argument('--font', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--sheet', help='also write one picture that shows all the results')
args = ap.parse_args()
SRC, OUT = pathlib.Path(args.src), pathlib.Path(args.out)
_fonts = {}


def font(px):
    if px not in _fonts:
        _fonts[px] = ImageFont.truetype(args.font, px)
    return _fonts[px]


def tl(s, F):
    return font(F).getlength(s)


def text(d, xy, s, F, fill=INK, anchor='mm'):
    d.text(xy, s, font=font(F), fill=fill, anchor=anchor)


def canvas(W, H):
    return Image.new('RGB', (W, H), 'white')


def duotone(im, warm=22 / 360, cool=248 / 360, edge=78 / 360, soft=26 / 360):
    """Warm hues become the lab orange and cool hues the lab blue; greys and lightness are kept."""
    a = np.asarray(im.convert('RGB')).astype(np.float32) / 255
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx, mn = a.max(-1), a.min(-1); d = mx - mn; v = mx
    s = np.where(mx > 0, d / np.maximum(mx, 1e-6), 0); m = d > 1e-6; dd = np.maximum(d, 1e-6)
    rc, gc, bc = (np.where(m, (mx - c) / dd, 0) for c in (r, g, b))
    h = np.where(r == mx, bc - gc, np.where(g == mx, 2 + rc - bc, 4 + gc - rc)); h = (h / 6) % 1
    isw = (h < edge) | (h >= 300 / 360)
    dist = np.minimum(np.abs(h - edge), np.minimum(np.abs(h - 300 / 360), np.abs(h + 1 - 300 / 360)))
    fade = np.clip(dist / soft, 0, 1); fade = fade * fade * (3 - 2 * fade)
    s2 = s * fade; h2 = np.where(isw, warm, cool); v2 = np.where(isw, v, v * (1 - 0.18 * s2))
    i = np.floor(h2 * 6).astype(int) % 6; fr = h2 * 6 - np.floor(h2 * 6)
    p, q, t = v2 * (1 - s2), v2 * (1 - fr * s2), v2 * (1 - (1 - fr) * s2); out = np.zeros_like(a)
    for k, (R, G, B) in enumerate(((v2, t, p), (q, v2, p), (p, v2, t), (p, q, v2), (t, p, v2), (v2, p, q))):
        mk = i == k; out[..., 0][mk] = R[mk]; out[..., 1][mk] = G[mk]; out[..., 2][mk] = B[mk]
    keep = s < 0.10; out[keep] = a[keep]
    return Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype(np.uint8))


def place(c, im, x, y, w, h):
    c.paste(im.resize((max(1, round(w)), max(1, round(h))), Image.LANCZOS), (round(x), round(y)))


# ---- Physics + AI: the four skill maps of S2S-JEPA Fig. 2 (a to d) -------------------------------
MAPS = ((14, 13, 830, 421), (863, 13, 1681, 421), (14, 482, 830, 894), (863, 482, 1681, 894))


def maps_source():
    p = Image.open(SRC / 'skill-maps-source.png').convert('RGB'); pad = 8; out = []
    for x0, y0, x1, y1 in MAPS:
        m = p.crop((x0 - pad, y0 - pad, x1 + pad, y1 + pad))
        ImageDraw.Draw(m).rectangle((0, 0, 84, 66), fill='white')      # the panel letter
        out.append(duotone(m))
    return out


def maps(W, H, F):
    crops = SOURCES['maps']; R = crops[0].width / crops[0].height
    mg = 0.012 * W; lab = tl('MSLP', F) + 0.55 * F; head = 1.45 * F; gap = rgap = 0.5 * F
    cw = min((W - 2 * mg - lab - gap) / 2, (H - 2 * mg - head - rgap) / 2 * R); ch = cw / R
    x0 = (W - (lab + 2 * cw + gap)) / 2; y0 = (H - (head + 2 * ch + rgap)) / 2
    c = canvas(W, H); d = ImageDraw.Draw(c)
    for k, m in enumerate(crops):
        place(c, m, x0 + lab + (k % 2) * (cw + gap), y0 + head + (k // 2) * (ch + rgap), cw, ch)
    for k, s in enumerate(('ECMWF', 'S2S-JEPA')):
        text(d, (x0 + lab + k * (cw + gap) + cw / 2, y0 + head * 0.45), s, F)
    for k, s in enumerate(('T2M', 'MSLP')):
        text(d, (x0, y0 + head + k * (ch + rgap) + ch / 2), s, F, anchor='lm')
    return c


# ---- Dynamical Systems Theory: the Lorenz attractor of the TLR paper, Fig. 2C ---------------------
def lorenz_source():
    t = Image.open(SRC / 'lorenz-source.png').convert('RGB')
    a = np.asarray(t).astype(int); L = a.mean(2); sat = a.max(2) - a.min(2)
    # the axes box is the hull of its pale grey walls; the tick numbers are the small dark marks outside it
    wall = (sat < 8) & (L >= 236) & (L <= 247); wall[:, 1290:] = False; wall = ndimage.binary_opening(wall, iterations=3)
    ys, xs = np.where(wall); pts = np.c_[xs, ys][::37]; hull = ConvexHull(pts)
    box = Image.new('L', t.size, 0); ImageDraw.Draw(box).polygon([tuple(map(int, pts[i])) for i in hull.vertices], fill=255)
    box = np.asarray(box) > 0; out = np.asarray(t).copy(); marks, _ = ndimage.label((L < 215) & (sat < 70)); n = 0
    gone = np.zeros(L.shape, bool)
    for k, s in enumerate(ndimage.find_objects(marks), 1):
        h = s[0].stop - s[0].start; w = s[1].stop - s[1].start
        if w < 130 and h < 95 and not box[(s[0].start + s[0].stop) // 2, (s[1].start + s[1].stop) // 2]:
            gone[s] |= marks[s] == k; n += 1
    kept = ndimage.binary_dilation((marks > 0) & ~gone, iterations=2)                 # axes, ticks, colour bar
    out[ndimage.binary_dilation(gone, iterations=10) & ~kept] = 255                   # the numbers and their soft edges
    nonw = out.min(2) < 235
    cols = np.where(nonw[:, 1300:].mean(0) > 0.55)[0]; bx0, bx1 = 1300 + cols.min(), 1300 + cols.max()
    rows = np.where(nonw[:, bx0:bx1 + 1].mean(1) > 0.8)[0]; by0, by1 = rows.min(), rows.max()
    ys, xs = np.where(nonw); x0, y0 = xs.min(), ys.min()
    t = duotone(Image.fromarray(out)).crop((x0, y0, xs.max() + 1, ys.max() + 1))
    print(f'  attractor: {n} tick-number marks removed; colour bar at x {bx0}-{bx1}, y {by0}-{by1}')
    return t, (bx1 - x0, by0 - y0, by1 - y0)


def lorenz(W, H, F):
    t, (bx, by0, by1) = SOURCES['lorenz']
    mg = 0.015 * W; labw = 0.3 * F + tl('0', F)
    sc = min((W - 2 * mg - labw) / t.width, (H - 2 * mg) / t.height); w, h = t.width * sc, t.height * sc
    ox, oy = (W - (w + labw)) / 2, (H - h) / 2
    c = canvas(W, H); place(c, t, ox, oy, w, h); d = ImageDraw.Draw(c)
    cap = -font(F).getbbox('1', anchor='ls')[1]; X = round(ox) + bx * sc + 0.3 * F
    text(d, (X, round(oy) + by0 * sc + cap), '1', F, anchor='ls'); text(d, (X, round(oy) + by1 * sc), '0', F, anchor='ls')
    return c


# ---- Computational Engineering: the road car, a still of the lab's video of the simulation --------
def car_source():
    s = Image.open(SRC / 'road-car-source.jpg').convert('RGB')
    a = np.asarray(s).astype(int); ys, xs = np.where(a.min(2) < 236)
    s = duotone(s).crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    # the wake leaves the frame of the still on the right: it fades out there, so that no straight cut shows
    b = np.asarray(s).astype(np.float32); x = np.arange(b.shape[1]) / b.shape[1]
    k = np.clip((1 - x) / 0.16, 0, 1); k = k * k * (3 - 2 * k)
    return Image.fromarray((255 - (255 - b) * k[None, :, None] + .5).astype(np.uint8))


def car(W, H, F):
    s = SOURCES['car']; mg = 0.012 * W
    sc = min((W - 2 * mg) / s.width, (H - 2 * mg) / s.height); w, h = s.width * sc, s.height * sc
    c = canvas(W, H); place(c, s, (W - w) / 2, (H - h) / 2, w, h)
    return c


# ---- Explainable AI until December 2026: two ECG leads with their relevance, Nature Machine
# Intelligence (2023) Fig. 1d. No longer in AREAS; to make it again, put this line back there:
#   ('ecg', ecg, 'ecg', ecg_source, 'jpg', 92)
LEADS = ((28, 33, 568, 128), (28, 171, 568, 266)); BAR = (609, 43, 647, 266)


def ecg_source():
    n = Image.open(SRC / 'ecg-source.png').convert('RGB')
    return [duotone(n.crop(b)) for b in LEADS], duotone(n.crop(BAR))


def ecg(W, H, F):
    leads, bar = SOURCES['ecg']; R = leads[0].width / leads[0].height
    mg = 0.012 * W; lab = tl('V2', F) + 0.6 * F; time_h = 1.35 * F; vgap = 0.9 * F
    c = canvas(W, H); d = ImageDraw.Draw(c)
    side = W / H >= 2.2                                   # the colour bar beside the leads, or under them
    if side:
        bgap, bw, blab = 1.6 * F, 0.9 * F, 0.4 * F + tl('Relevance', F)
        sw = min(W - 2 * mg - lab - bgap - bw - blab, (H - 2 * mg - time_h - vgap) / 2 * R); sh = sw / R
        tw, th = lab + sw + bgap + bw + blab, 2 * sh + vgap + time_h
    else:
        lgap, bh = 1.0 * F, 0.75 * F
        sw = min(W - 2 * mg - lab, (H - 2 * mg - time_h - vgap - lgap - bh) / 2 * R); sh = sw / R
        tw, th = lab + sw, 2 * sh + vgap + time_h + lgap + bh
    x0, y0 = (W - tw) / 2, (H - th) / 2; sx = x0 + lab
    for k, name in enumerate(('V1', 'V2')):
        y = y0 + k * (sh + vgap); place(c, leads[k], sx, y, sw, sh); text(d, (sx - 0.45 * F, y + sh / 2), name, F, anchor='rm')
    text(d, (sx + sw / 2, y0 + 2 * sh + vgap + time_h * 0.55), 'Time', F, fill=GREY)
    if side:
        bx = sx + sw + bgap; bh2 = 2 * sh + vgap; place(c, bar, bx, y0, bw, bh2); X = round(bx) + bw + 0.4 * F
        cap = -font(F).getbbox('+', anchor='ls')[1]
        text(d, (X, y0 + cap + 2), '+', F, anchor='ls'); text(d, (X, y0 + bh2), '\u2212', F, anchor='ls')
        text(d, (X, y0 + bh2 / 2), 'Relevance', F, fill=GREY, anchor='lm')
    else:
        bw2 = 0.36 * sw; items = tl('Relevance', F) + 0.7 * F + tl('\u2212', F) + 0.35 * F + bw2 + 0.35 * F + tl('+', F)
        x = sx + (sw - items) / 2; y = y0 + th - bh / 2
        text(d, (x, y), 'Relevance', F, fill=GREY, anchor='lm'); x += tl('Relevance', F) + 0.7 * F
        text(d, (x, y), '\u2212', F, anchor='lm'); x += tl('\u2212', F) + 0.35 * F
        place(c, bar.rotate(-90, expand=True), x, y - bh / 2, bw2, bh); x += bw2 + 0.35 * F
        text(d, (x, y), '+', F, anchor='lm')
    return c


# ---- Explainable AI: the autoencoder of "Explainable AI: Learning from the Learners" (Nature
# Communications, 2026), Fig. 2, drawn again. A film of a swinging pendulum goes in on the left and
# comes out on the right; the two nodes in the middle are the coordinates that the network finds,
# and under them is the equation of motion that is then learned in those coordinates.
LAYERS = (7, 5, 3, 2, 3, 5, 7)      # nodes in each layer; the smallest layer is the latent one
EQUATION = r'$\ddot{\theta} = -\dfrac{g}{L}\,\sin(\theta) - \delta\,\dot{\theta}$'
WIRE = (160, 166, 175)


def equation(px, colour):
    """The equation as a picture with a clear background, letters px high. The site's typeface has
    no Greek letters, so matplotlib sets the equation in its own sans-serif (DejaVu Sans)."""
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib.figure import Figure
    with matplotlib.rc_context({'mathtext.fontset': 'dejavusans'}):
        fig = Figure(dpi=72); fig.patch.set_alpha(0)
        fig.text(0, 0, EQUATION, fontsize=px, color=[c / 255 for c in colour])
        b = io.BytesIO(); fig.savefig(b, format='png', bbox_inches='tight', pad_inches=0.02, transparent=True)
    return Image.open(b).convert('RGBA')


def autoencoder(W, H, F):
    S = 3; im = Image.new('RGB', (W * S, H * S), 'white'); d = ImageDraw.Draw(im)
    lw = max(2, round(F / 15))
    eq = equation(1.05 * F * S, ORANGE); ew, eh = eq.width / S, eq.height / S
    mg = 0.02 * W; gap_eq = 0.55 * F; n = max(LAYERS); nl = len(LAYERS)
    # everything is sized in pitches (the distance between two nodes of a layer): the side of a
    # pendulum frame, the gap between a frame and the network, and the distance between layers
    k_frame, k_gap, k_layer = (3.4, 1.0, 2.1) if W / H >= 2.2 else (2.8, 0.7, 1.55)
    pitch = min((H - 2 * mg - gap_eq - eh) / (n - 1 + 0.9), (W - 2 * mg) / (2 * k_frame + 2 * k_gap + (nl - 1) * k_layer + 0.9))
    r = 0.31 * pitch; side = k_frame * pitch; gap = k_gap * pitch; dx = k_layer * pitch
    net_w = (nl - 1) * dx + 2 * r; total_w = 2 * side + 2 * gap + net_w; net_h = (n - 1) * pitch + 2 * r
    x0 = (W - total_w) / 2; y0 = (H - (net_h + gap_eq + eh)) / 2; cy = y0 + net_h / 2
    pos = [[(x0 + side + gap + r + i * dx, cy + (j - (m - 1) / 2) * pitch) for j in range(m)] for i, m in enumerate(LAYERS)]
    for a, b in zip(pos, pos[1:]):
        for p in a:
            for q in b:
                d.line([(p[0] * S, p[1] * S), (q[0] * S, q[1] * S)], fill=WIRE, width=max(2, round(lw * S * 0.45)))
    for m, layer in zip(LAYERS, pos):
        latent = m == min(LAYERS); rr = r * (1.12 if latent else 1)
        for x, y in layer:
            d.ellipse([(x - rr) * S, (y - rr) * S, (x + rr) * S, (y + rr) * S], fill=ORANGE if latent else BLUE,
                      outline=ORANGE if latent else BLUE, width=lw * S)

    def pendulum(fx):
        fy = cy - side / 2; pw = round(1.5 * lw * S)      # a little heavier than the wires
        d.rectangle([fx * S, fy * S, (fx + side) * S, (fy + side) * S], fill='white', outline=BLUE, width=pw)
        px, py = fx + 0.56 * side, fy + 0.16 * side; L = 0.62 * side; a0, a1 = math.radians(24), -math.radians(24)
        at = lambda t, u=1.0: ((px - u * L * math.sin(t)) * S, (py + u * L * math.cos(t)) * S)
        for k in range(1, 9):       # the path of the swing, dashed
            d.line([at(a0 + (a1 - a0) * (k + u) / 9) for u in np.linspace(0.18, 0.72, 6)], fill=BLUE, width=pw, joint='curve')
        for k in range(6):          # the rod at the other end of the swing, dashed
            d.line([at(a1, (k + 0.15) / 6), at(a1, (k + 0.7) / 6)], fill=BLUE, width=pw)
        d.line([at(a0, 0), at(a0)], fill=BLUE, width=pw)
        (bx, by), rb, rp = at(a0), 0.105 * side * S, 0.028 * side * S
        d.ellipse([bx - rb, by - rb, bx + rb, by + rb], fill='white', outline=BLUE, width=pw)
        d.ellipse([px * S - rp, py * S - rp, px * S + rp, py * S + rp], fill=GREY)

    pendulum(x0); pendulum(x0 + total_w - side)
    im.paste(eq, (round((W / 2 - ew / 2) * S), round((y0 + net_h + gap_eq) * S)), eq)
    return im.resize((W, H), Image.LANCZOS)


# ---- Language Models: the model panel of OmniSapiens Fig. 1, drawn again as boxes and arrows ------
TOKENS = 'ogobbbobgobbg'      # 13 input tokens: from an encoder (o), from the text (b), other (g)


def model(W, H, F):
    S = 3; im = Image.new('RGB', (W * S, H * S), 'white'); d = ImageDraw.Draw(im); labels = []
    lw = max(2, round(F / 15))

    def box(x0, y0, x1, y1, k, name=None, r=None):
        r = 0.22 * F if r is None else r
        d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=r * S, fill=TINT[k][0], outline=TINT[k][1], width=lw * S)
        if name: labels.append(((x0 + x1) / 2, (y0 + y1) / 2, name))

    def shape(pts, k, name):
        P = [(x * S, y * S) for x, y in pts]; d.polygon(P, fill=TINT[k][0]); d.line(P + P[:2], fill=TINT[k][1], width=lw * S, joint='curve')
        labels.append((sum(x for x, _ in pts) / 4, sum(y for _, y in pts) / 4, name))

    def arrow(x0, y0, x1, y1):
        n = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / n, (y1 - y0) / n; hl, hw = 0.36 * F, 0.19 * F
        bx, by = x1 - ux * hl, y1 - uy * hl
        d.line([(x0 * S, y0 * S), (bx * S, by * S)], fill=INK, width=lw * S)
        d.polygon([(x1 * S, y1 * S), ((bx - uy * hw) * S, (by + ux * hw) * S), ((bx + uy * hw) * S, (by - ux * hw) * S)], fill=INK)

    n = len(TOKENS)
    if W / H >= 2.2:
        # left to right: input, encoder, projection, tokens, the language model, its output tokens
        my = 0.07 * H; Hc = H - 2 * my; tk = Hc / (n + (n - 1) * 0.3); pitch = 1.3 * tk
        we, wp, wt = tl('Vision encoder', F) + 1.2 * F, tl('Projection', F) + 0.9 * F, tl('Text', F) + 1.3 * F
        a, g, aout = 0.95 * F, 0.4 * F, 1.5 * F; he, hp = 2.3 * F, 1.75 * F
        fixed = a + we + a + wp + a + tk + g + g + tk + 0.35 * F + aout
        wl = min(0.96 * W - fixed, Hc * min(1.6, max(1.0, 0.46 * W / H)))
        x = (W - (fixed + wl)) / 2; xe = x + a; xp = xe + we + a; xt = xp + wp + a; xl = xt + tk + g; xo = xl + wl + g
        row = lambda i: my + tk / 2 + i * pitch
        for i, name in ((2, 'Vision encoder'), (6, 'Audio encoder')):
            y = row(i); arrow(x, y, xe, y)
            shape([(xe, y - he / 2), (xe + we, y - he * 0.36), (xe + we, y + he * 0.36), (xe, y + he / 2)], 'o', name)
            arrow(xe + we, y, xp, y); box(xp, y - hp / 2, xp + wp, y + hp / 2, 'b', 'Projection'); arrow(xp + wp, y, xt, y)
        y = row(10); xb = xe + (we - wt) / 2; arrow(x, y, xb, y); box(xb, y - hp / 2, xb + wt, y + hp / 2, 'b', 'Text'); arrow(xb + wt, y, xt, y)
        for i, k in enumerate(TOKENS):
            box(xt, my + i * pitch, xt + tk, my + i * pitch + tk, k, r=0.2 * tk); box(xo, my + i * pitch, xo + tk, my + i * pitch + tk, 'b', r=0.2 * tk)
        box(xl, my, xl + wl, my + Hc, 'o', 'LLM backbone', r=0.9 * F)
        arrow(xo + tk + 0.35 * F, row(6), xo + tk + 0.35 * F + aout, row(6))
    else:
        # top to bottom, for the boxes that are not wide
        wc = max(tl('encoder', F), tl('Projection', F)) + 0.9 * F; gx = 0.6 * F; P = wc + gx
        tk = 0.82 * F; pitch = P / 4; wl = (n - 1) * pitch + tk + 0.9 * F
        ain, hb, a, hp, g, aout = 0.75 * F, 2.9 * F, 0.8 * F, 1.6 * F, 0.35 * F, 1.1 * F
        fixed = ain + hb + a + hp + a + tk + g + g + tk + 0.3 * F + aout
        hl = min(0.95 * H - fixed, 5.0 * F); y = (H - (fixed + hl)) / 2
        ye = y + ain; yp = ye + hb + a; yt = yp + hp + a; yl = yt + tk + g; yo = yl + hl + g
        cx = [W / 2 + (i - 1) * P for i in range(3)]; xl = W / 2 - wl / 2
        for i, name in ((0, 'Vision\nencoder'), (1, 'Audio\nencoder')):
            arrow(cx[i], y, cx[i], ye)
            shape([(cx[i] - wc / 2, ye), (cx[i] + wc / 2, ye), (cx[i] + wc * 0.42, ye + hb), (cx[i] - wc * 0.42, ye + hb)], 'o', name)
            arrow(cx[i], ye + hb, cx[i], yp); box(cx[i] - wc / 2, yp, cx[i] + wc / 2, yp + hp, 'b', 'Projection'); arrow(cx[i], yp + hp, cx[i], yt)
        arrow(cx[2], y, cx[2], ye); box(cx[2] - wc / 2, ye, cx[2] + wc / 2, ye + hp, 'b', 'Text'); arrow(cx[2], ye + hp, cx[2], yt)
        x0 = W / 2 - (n - 1) * pitch / 2 - tk / 2
        for i, k in enumerate(TOKENS):
            box(x0 + i * pitch, yt, x0 + i * pitch + tk, yt + tk, k, r=0.2 * tk); box(x0 + i * pitch, yo, x0 + i * pitch + tk, yo + tk, 'b', r=0.2 * tk)
        box(xl, yl, xl + wl, yl + hl, 'o', 'LLM backbone', r=0.9 * F)
        arrow(W / 2, yo + tk + 0.3 * F, W / 2, yo + tk + 0.3 * F + aout)
    im = im.resize((W, H), Image.LANCZOS); d = ImageDraw.Draw(im)
    for x, y, s in labels:
        lines = s.split('\n')
        for j, line in enumerate(lines):
            text(d, (x, y + (j - (len(lines) - 1) / 2) * 1.12 * F), line, F)
    return im


AREAS = (('skill-maps', maps, 'maps', maps_source, 'jpg', 86), ('lorenz', lorenz, 'lorenz', lorenz_source, 'jpg', 90),
         ('road-car', car, 'car', car_source, 'jpg', 90), ('autoencoder', autoencoder, None, None, 'png', None), ('model', model, None, None, 'png', None))
SOURCES = {key: load() for _, _, key, load, _, _ in AREAS if key}
OUT.mkdir(parents=True, exist_ok=True); made = {}
for name, draw, _, _, ext, q in AREAS:
    for suffix, (W, H, F) in SHAPES.items():
        im = draw(W, H, F); f = OUT / f'{name}{suffix}.{ext}'
        if ext == 'jpg': im.save(f, 'JPEG', quality=q, subsampling=0)
        else: im.quantize(128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(f)
        made[(name, suffix)] = im; print(f'{f.name:24} {W}x{H}  {f.stat().st_size // 1024} k')
if args.sheet:
    k = 0.4; rows = [(n, [made[(n, s)] for s in SHAPES]) for n, *_ in AREAS]
    widths = [round(W * k) for W, _, _ in SHAPES.values()]; hmax = round(760 * k)
    sheet = Image.new('RGB', (sum(widths) + 40, len(rows) * (hmax + 10) + 10), (150, 150, 150))
    for r, (_, ims) in enumerate(rows):
        x = 10
        for im, w in zip(ims, widths):
            t = im.convert('RGB').resize((w, round(im.height * k)), Image.LANCZOS); sheet.paste(t, (x, 10 + r * (hmax + 10))); x += w + 10
    sheet.save(args.sheet)

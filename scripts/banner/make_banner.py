#!/usr/bin/env python3
"""The picture in the black band at the top of the home page.

It shows a damped pendulum,

    theta'' = -sin(theta) - 0.3 theta'

in the plane of angle (across) and angular speed (up). Each line is one trajectory. The pendulum
comes to rest hanging down, at theta = 0, 2 pi, 4 pi, ...; a trajectory is drawn in orange or in
blue by the rest position it ends in, and it thins out as it comes close to that position.
Trajectories enter along the top and the bottom, evenly spaced.

The lines have one width and the colours of the lab's banner, on black. The pictures are
written as SVG, so they stay sharp at any size:

    pendulum.svg          2880 x 900   the band on desktops and tablets
    pendulum-narrow.svg   1440 x 900   the band on phones (two rest positions)

Usage:
    python3 make_banner.py ../../static/images/banner

Needs numpy.
"""
import math, pathlib, sys
import numpy as np

ORANGES = ('#dd9454', '#dc7333', '#dc5424')      # the three oranges of the banner, one for each orange position in turn
BLUE = '#647cee'
DAMPING = 0.3
SPEED = 3.3                     # the angular speed at the top and bottom edges of the picture
PER_POSITION = 7                # trajectories that enter along each edge, for each rest position
E_FULL, E_STOP = 0.95, 0.30     # a line thins out between these energies, and ends at the second


def trajectories(t0, t1):
    """Integrate (RK4) the trajectories that cross the picture; returns angle and speed over time."""
    f = lambda v: np.array([v[1], -np.sin(v[0]) - DAMPING * v[1]])
    span = t1 - t0; n = int(PER_POSITION * (span / (2 * math.pi) + 12))
    top = np.linspace(t0 - 24 * math.pi, t1, n, endpoint=False)          # these move to the right
    bottom = np.linspace(t0, t1 + 24 * math.pi, n, endpoint=False)       # these move to the left
    v = np.array([np.r_[top, bottom], np.r_[np.full(n, 1.04 * SPEED), np.full(n, -1.04 * SPEED)]])
    track = [v]; dt = 0.01
    for _ in range(4000):
        k1 = f(v); k2 = f(v + dt / 2 * k1); k3 = f(v + dt / 2 * k2); k4 = f(v + dt * k3)
        v = v + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4); track.append(v)
    track = np.array(track)
    return track[:, 0], track[:, 1], np.round(v[0] / (2 * math.pi)).astype(int)


def simplify(p, tol):
    """Douglas-Peucker: the fewest points of the line p that stay within tol of it."""
    keep = np.zeros(len(p), bool); keep[[0, -1]] = True; stack = [(0, len(p) - 1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2: continue
        d = p[b] - p[a]; q = p[a + 1:b] - p[a]; n = math.hypot(*d)
        dist = np.abs(d[0] * q[:, 1] - d[1] * q[:, 0]) / n if n > 0 else np.hypot(q[:, 0], q[:, 1])
        i = int(np.argmax(dist))
        if dist[i] > tol:
            keep[a + 1 + i] = True; stack += [(a, a + 1 + i), (a + 1 + i, b)]
    return p[keep]


def num(v):
    s = f'{v:.1f}'
    return s[:-2] if s.endswith('.0') else s


def path(points, close=False):
    return 'M' + 'L'.join(f'{num(x)} {num(y)}' for x, y in points) + ('Z' if close else '')


def picture(out, width, height, periods, line):
    """One picture: `periods` rest positions across the width, lines `line` pixels wide."""
    half = periods * math.pi; t0, t1 = math.pi - half, math.pi + half       # centred between two rest positions
    TH, OM, rest = trajectories(t0, t1)
    sx = lambda t: (t - t0) / (t1 - t0) * width; sy = lambda o: height / 2 - o / SPEED * height / 2
    strokes = {}; tails = {}; margin = 4 * line
    for j in range(TH.shape[1]):
        t, o = TH[:, j], OM[:, j]; home = 2 * math.pi * rest[j]
        near = np.abs(t - home) < math.pi; e = 0.5 * o ** 2 + 1 - np.cos(t - home)
        end = int(np.argmax(near & (e <= E_STOP))) or len(t)
        p = np.c_[sx(t[:end]), sy(o[:end])]
        w = np.where(near, np.clip((e - E_STOP) / (E_FULL - E_STOP), 0, 1) ** 0.9, 1.0)[:end]
        inside = (p[:, 0] > -margin) & (p[:, 0] < width + margin) & (p[:, 1] > -margin) & (p[:, 1] < height + margin)
        if not inside.any(): continue
        colour = ORANGES[(rest[j] // 2) % 3] if rest[j] % 2 == 0 else BLUE
        full = np.where(w >= 0.999)[0]; full = full[inside[full]]
        if len(full) > 1:
            # the part of full width: one or more runs inside the picture
            for run in np.split(full, np.where(np.diff(full) > 1)[0] + 1):
                if len(run) > 1: strokes.setdefault(colour, []).append(path(simplify(p[run[0]:run[-1] + 1], 0.12)))
        thin = np.where(w < 0.999)[0]
        if len(thin) > 2 and inside[thin].any():
            # the part that thins out: its outline, filled. It starts one point early, to join the line of full width.
            q = p[max(thin[0] - 1, 0):]; h = line / 2 * np.maximum(w[max(thin[0] - 1, 0):], 0.03)
            s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; at = np.arange(0, s[-1], 3.0)
            q = np.c_[np.interp(at, s, q[:, 0]), np.interp(at, s, q[:, 1])]; h = np.interp(at, s, h)
            d = np.gradient(q, axis=0); d /= np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-9)[:, None]; nrm = np.c_[-d[:, 1], d[:, 0]]
            left = simplify(q + nrm * h[:, None], 0.08); right = simplify((q - nrm * h[:, None])[::-1], 0.08)
            tails.setdefault(colour, []).append(path(np.r_[left, right], close=True))
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
             f'<rect width="{width}" height="{height}"/>']
    for colour in (*ORANGES, BLUE):
        if colour in strokes:
            parts.append(f'<path fill="none" stroke="{colour}" stroke-width="{num(line)}" stroke-linecap="round" stroke-linejoin="round" d="{"".join(strokes[colour])}"/>')
        if colour in tails:
            parts.append(f'<path fill="{colour}" d="{"".join(tails[colour])}"/>')
    parts.append('</svg>')
    out.write_text('\n'.join(parts) + '\n', encoding='utf-8')
    print(f'{out.name:22} {width}x{height}  {out.stat().st_size // 1024} k')


if __name__ == '__main__':
    folder = pathlib.Path(sys.argv[1]); folder.mkdir(parents=True, exist_ok=True)
    picture(folder / 'pendulum.svg', 2880, 900, periods=2.6, line=7)
    picture(folder / 'pendulum-narrow.svg', 1440, 900, periods=1.6, line=9)

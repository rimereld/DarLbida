"""Maarif: the Twin Center on the corner of Boulevard Zerktouni and Boulevard Al Massira, with the boulevards and houses around it.
/Applications/Blender.app/Contents/MacOS/Blender -b -P blender/maarif.py
Real: towers, podium, streets and mapped houses (OpenStreetMap, maps/maarif.json); tower fronts counted on free photos from Wikimedia Commons (Maarif, panoramio 2 and 7, CC BY 3.0; Twin Center, CC BY-SA 3.0). Invented: signs, shops, blocks that the map leaves empty.
Local frame: x = east, y = north, z up; 0 = 33.5866 N 7.6325 W, in front of the towers. Written to kit/places/maarif."""
import json, os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); PLACE = 'maarif'; P = json.load(open(ROOT + '/scripts/places.json'))[PLACE]; OUT = f'{ROOT}/kit/places/{PLACE}'; os.makedirs(OUT, exist_ok=True)
exec(open(f'{ROOT}/blender/place_lib.py').read()); exec(open(f'{ROOT}/blender/place_kit.py').read()); TOP = 300.
g = np.random.default_rng(21); MAPS = json.load(open(ROOT + '/maps/maarif.json'))['ways']; way = {w['id']: np.array([loc(p) for p in w['pts']]) for w in MAPS}
def ccw(p): p = np.asarray(p, float); p = p[:-1] if np.hypot(*(p[0] - p[-1])) < .01 else p; return p if area(p) > 0 else p[::-1]
def part(f, a, b): s = open(f'{ROOT}/blender/{f}').read(); i = s.index(a); return s[i:s.index(b, i)]
exec(part('market.py', '# ------------------------------------------------ drawing on a wall plane', 'def horseshoe(')); KERB = .14; exec(open(f'{ROOT}/blender/casa_facades.py').read()); rr = random.Random(21)
exec(open(f'{ROOT}/blender/shop_windows.py').read())
TS, TG, TF, TD, TB, GW = [Buf() for _ in range(6)]; cs = lambda a=.8, b=1.: (1, 0, float(g.uniform(a, b)))
# ------------------------------------------------ the towers: single, double and five-storey windows, little drain notches in rows
H, BAND, FL = 115., 5.6, 3.86
def notch(S, x, z, w, B=None, d=.012): (B or TD).poly([S.p(x - w / 2, z, d), S.p(x, z - w * .8, d), S.p(x + w / 2, z, d)], [(0, 0)] * 3, (.05, .045, .04))
def glazing(S, x0, x1, z0, z1, floors, cols, dep=.5):      # glass wall behind an opening: one pane per floor and half bay, pale floor bands, thin bars
    h = (z1 - z0) / floors; n = max(1, cols * 2); w = (x1 - x0) / n
    for f in range(floors):
        for i in range(n): S.quad(TG, x0 + i * w, x0 + (i + 1) * w, z0 + f * h, z0 + (f + 1) * h, -dep + float(g.uniform(-.004, .004)), (1, 0, float(g.uniform(0, 1))))
        if f: S.box(TF, x0, x1, z0 + f * h - .32, z0 + f * h + .30, -dep, -dep + .07, (1, 0, float(g.uniform(.35, .6))))
        S.box(TF, x0, x1, z0 + f * h + 1.15, z0 + f * h + 1.21, -dep, -dep + .05, (1, 0, .3))
    for i in range(n + 1): e = .07 if i % 2 == 0 else .035; x = min(max(x0 + i * w, x0 + e), x1 - e); S.box(TF, x - e, x + e, z0, z1, -dep, -dep + .10, (1, 0, .4))
def tower(r, blank, sign):
    for a, b in zip(r, np.roll(r, -1, 0)):
        S = Side(a, b)
        if S.l < 3: S.quad(TS, 0, S.l, 0, H, 0, cs()); continue
        bl = float(S.n @ blank) > .8; z = H - BAND; m = .19 * S.l; w = (S.l - 2 * m) / 5
        pane(S, TS, sbox(0, z, S.l, H), 0, cs())
        if sign and not bl and S.n[1] > -.5: pass
        else: [notch(S, S.l * (k + .5) / 8, H - 1.9, 1.05) for k in range(8)]
        for n in (1, 1, 2, 2, 1, 5, 1, 5, 1, 5, 2):
            z0 = z - n * FL; c = cs(.84)
            if bl:
                for f in range(n): S.quad(TS, 0, S.l, z0 + f * FL, z0 + (f + 1) * FL, 0, cs(.84)); [notch(S, x, z0 + f * FL, .20) for k in range(4) for x in (.9 + k * 1.05, S.l - .9 - k * 1.05)]
                z = z0; continue
            a0, a1 = z0 + .55, z - .42; HO = [(m + i * w + .36, m + (i + 1) * w - .36, 1) for i in range(5)] if n < 3 else [(m + .36, m + w - .36, 1), (m + w + .36, m + 4 * w - .36, 3), (m + 4 * w + .36, m + 5 * w - .36, 1)]
            pane(S, TS, sbox(0, z0, S.l, z).difference(unary_union([sbox(u, a0, v, a1) for u, v, _ in HO])), 0, c)
            for u, v, k in HO: reveal(S, TS, [(u, a0), (u, a1), (v, a1), (v, a0), (u, a0)], 0, -.5, c); glazing(S, u, v, a0, a1, n, k)
            for f in range(n): [notch(S, x, z0 + f * FL + .1, .20) for k in range(4) for x in (.8 + k * (m - 1.2) / 3.6, S.l - .8 - k * (m - 1.2) / 3.6)]
            z = z0
        # lobby: tall glass between deep piers
        if bl: S.quad(TS, 0, S.l, 0, z, 0, cs())
        else:
            HO = [(1.6 + i * (S.l - 2.4) / 6, 1.6 + (i + 1) * (S.l - 2.4) / 6 - .8) for i in range(6)]; pane(S, TS, sbox(0, 0, S.l, z).difference(unary_union([sbox(u, .2, v, z - 2.2) for u, v in HO])), 0, cs())
            for u, v in HO: reveal(S, TS, [(u, .2), (u, z - 2.2), (v, z - 2.2), (v, .2), (u, .2)], 0, -1.1, cs()); glazing(S, u, v, .2, z - 2.2, 2, 1, 1.1)
    q = offset(r, .5); TS.flat([q], H - 1.1, cs(.5, .6))
    for a, b, c, d in zip(r, np.roll(r, -1, 0), np.roll(q, -1, 0), q): TS.poly([(*a, H), (*b, H), (*c, H), (*d, H)], [a, b, c, d], cs()); TS.poly([(*c, H - 1.1), (*d, H - 1.1), (*d, H), (*c, H)], [(0, 0), (5, 0), (5, 1), (0, 1)], cs())
    mc = r.mean(0); box(TS, mc + (2, -1), 9, 7, H - 1.1, H + 2.6, .1, cs(.6, .8)); [box(TF, mc + (x, y), 1.6, 1.2, H - 1.1, H + .6, .1, (1, 0, .5)) for x, y in ((-7, 5), (-7, 2), (7, 7), (-4, -8))]
    if sign:      # violet band with the sign of an invented phone company, and its aerials
        for a, b in zip(r, np.roll(r, -1, 0)):
            S = Side(a, b)
            if float(S.n @ blank) > .5 or S.n[1] < -.5: continue
            S.box(TB, -.35, S.l + .35, H - BAND, H + .35, -.02, .38, (.085, .008, .075)); write(GW, S, sign, S.l / 2, H - BAND / 2 + .15, 3.1, .40, (.80, .78, .80), 1, S.l * .74)
        for x, y, h in ((-3, 4, 9.5), (1, 6, 7), (5, 3, 6.5), (3, 7, 5)):
            p = mc + (x, y); [tube(TD, [(*(p + .35 * np.array((math.cos(a), math.sin(a)))), H - 1), (*(p + .16 * np.array((math.cos(a), math.sin(a)))), H + h)], .035, 5, (.35, .35, .36)) for a in (0, 2.09, 4.19)]; [tube(TD, [(*(p + .3 * np.array((math.cos(a + k * 1.05), math.sin(a + k * 1.05)))), H + k * .9) for k in (0, 1)] , .02, 4, (.35, .35, .36)) for a in (0, 2, 4)]
            for k in range(7): t = g.uniform(0, 6.28); z = H + h * g.uniform(.35, .98); q_ = p + .55 * np.array((math.cos(t), math.sin(t))); box(TD, q_, .18, .30, z, z + float(g.choice((.6, 1.3))), t, (.55, .55, .54)); tube(TD, [(*p, z + .3), (*q_, z + .3)], .02, 4, (.35, .35, .36))
TW_, TE_ = ccw(way[97667268]), ccw(way[75698627]); TW_ = ccw(Polygon(TW_).simplify(.3).exterior.coords); tower(TW_, np.array((1., 0)), 'ALLO'); tower(TE_, np.array((-1., 0)), None)
# ------------------------------------------------ the podium: a white triangle of shops, blank ends with the name, small square windows
POD = unary_union([Polygon(way[i]).buffer(.02) for i in (416499076, 416499077, 416499078)]).buffer(.3, join_style=2).buffer(-.3, join_style=2).simplify(.4); POD = max(rings(POD), key=lambda q: q.area); pr = ccw(POD.exterior.coords); HP = 16.4; HULL = unary_union([POD, Polygon(TW_), Polygon(TE_)]).convex_hull; COURT = HULL.difference(POD)
SN = [("QAHWA D LBORJ", (.02, .10, .06)), ("HWAYEJ W SEBBAT", (.35, .02, .02)), ("DAR ZWINA", (.05, .04, .05)), ("SEBBAT ZWIN", (.03, .08, .30)), ("LMAGANA", (.02, .02, .02)), ("SNACK BNIN", (.45, .16, .02)), ("LIBRAIRIE KTABI", (.05, .14, .20)), ("OPTIQUE CHOUF", (.30, .30, .28)), ("LA MODE DYALNA", (.04, .03, .04))]; ns = 0
for a, b in zip(pr, np.roll(pr, -1, 0)):
    S = Side(a, b); out = POD.convex_hull.exterior.distance(Point(*S.p(S.l / 2, 0)[:2])) < 1.5; c = cs(.86)
    if S.l < 4: S.quad(TS, 0, S.l, 0, HP, 0, c); continue
    if S.l < 14 and out:      # blank end, lit from above, with the name of the place
        S.quad(TS, 0, S.l, 0, HP, 0, c); [notch(S, .7 + k * (S.l - 1.4) / 9, z, .2) for z in (4.6, 8.4) for k in range(10)]
        for i, t in enumerate(('Casa', 'Jouj Lbraj')): write(TD, S, t, S.l * .47, HP - 2.6 - i * 1.55, (1.15, 1.15)[i], .10, (.10, .065, .035), 3, S.l * .74)
        for x in (.25, .55, .8): tube(TD, [S.p(S.l * x, HP + .1, -.2), S.p(S.l * x, HP + .5, .5), S.p(S.l * x, HP + .45, 1.1)], .03, 6, (.2, .2, .2)); S.box(TD, S.l * x - .2, S.l * x + .2, HP + .3, HP + .5, 1.0, 1.3, (.25, .25, .25))
        continue
    n = max(1, round(S.l / 5.4)); w = S.l / n; HO = [(k * w + .55, (k + 1) * w - .55) for k in range(n)]; k2_ = max(1, round(S.l / 2.45)); w2 = S.l / k2_; SQ = [(k * w2 + w2 / 2 - .55, z) for k in range(k2_) for z in ((6.6, 10.0, 13.1) if out else (6.2, 9.6, 12.8)) if k % 6 != 5]
    pane(S, TS, sbox(0, 0, S.l, HP).difference(unary_union([sbox(u, .16, v, 3.55) for u, v in HO] + [sbox(x, z, x + 1.1, z + 1.25) for x, z in SQ])), 0, c)
    for x, z in SQ: reveal(S, TS, [(x, z), (x, z + 1.25), (x + 1.1, z + 1.25), (x + 1.1, z), (x, z)], 0, -.42, c); S.quad(TG, x, x + 1.1, z, z + 1.25, -.4, (1, 0, float(g.uniform(0, 1)))); S.box(TF, x + .52, x + .58, z, z + 1.25, -.4, -.34, (1, 0, .4))
    for u, v in HO:      # shop windows with goods lit behind them
        reveal(S, TS, [(u, .16), (u, 3.55), (v, 3.55), (v, .16), (u, .16)], 0, -.6, c); s_ = SN[ns % len(SN)]; ns += 1; vitrine(S, u, v, .55, 2.98, .5, ('cakes', 'clothes', 'decor', 'shoes', 'watches', 'cakes', 'books', 'glasses', 'clothes')[(ns - 1) % 9]); S.box(TD, u, v, .16, .55, -.6, -.45, (.05, .05, .05)); S.box(TB, u, v, 2.98, 3.55, -.55, -.12, s_[1]); write(GW, S, s_[0], (u + v) / 2, 3.27, .30, -.12, (.75, .73, .68), ns % 4, (v - u) * .8); dx = u + (v - u) * .62
        for x in (u + .03, dx, dx + 1.0, v - .03): S.box(TD, x - .03, x + .03, .16, 3.0, -.52, -.44, (.07, .07, .075))
        S.box(TD, dx + .1, dx + .13, .95, 1.35, -.44, -.38, (.5, .5, .5))
    [notch(S, .8 + k * 1.2, 4.75, .2) for k in range(int((S.l - 1) / 1.2))]; S.box(TS, 0, S.l, 3.9, 4.15, 0, .35, c)
    if out and S.l > 40: write(TD, S, 'GALERIE JOUJ LBRAJ', S.l * .16, 15.35, .85, .08, (.30, .05, .02), 1, 12)
q = offset(pr, .35); TS.flat([q], HP - .9, cs(.45, .55))
for a, b, c, d in zip(pr, np.roll(pr, -1, 0), np.roll(q, -1, 0), q): TS.poly([(*a, HP), (*b, HP), (*c, HP), (*d, HP)], [a, b, c, d], cs()); TS.poly([(*c, HP - .9), (*d, HP - .9), (*d, HP), (*c, HP)], [(0, 0), (5, 0), (5, 1), (0, 1)], cs())
exec(open(f'{ROOT}/blender/maarif_hotel.py').read()); exec(open(f'{ROOT}/blender/maarif_street.py').read())
vitrines_done(ext)
for n_, b, m_, s_ in (('Stone', TS, 'M_TwinConcrete', 0), ('Glass', TG, 'M_TwinGlass', 0), ('Frame', TF, 'M_FrameWhite', 0), ('Dark', TD, 'M_VCMatte', 0), ('Band', TB, 'M_VCSatin', 0), ('Letters', GW, 'M_TwinSign', 0)): emit(n_, b, m_, s_)
pieces('Tw', ['Stone', 'Glass', 'Frame', 'Dark', 'Band', 'Letters', 'HotelBlades', 'HotelScreen'], 30., False); pieces('Town', TOWN, 50., False); pieces('Ext', EXT, 60., False)
finish()

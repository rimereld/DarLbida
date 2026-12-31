"""Bab Marrakech, the stone gate of the old medina, with the rampart, the street market and the houses on both sides.
/Applications/Blender.app/Contents/MacOS/Blender -b -P blender/gate.py
Real: the line of the wall, the streets and the lanes (OpenStreetMap, maps/bab_marrakech.json); gate, towers and carving measured on mimi's photo references/C6.jpg. Invented: the stalls (as in the photo), the minaret seen through the arch, the houses.
Local frame: x = along the wall (towards the left as you look at the gate), y = out of the medina, z up, 0 = middle of the gate on the face of the rampart. Written to kit/places/bab_marrakech."""
import json, os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); PLACE = 'bab_marrakech'; P = json.load(open(ROOT + '/scripts/places.json'))[PLACE]; OUT = f'{ROOT}/kit/places/{PLACE}'; os.makedirs(OUT, exist_ok=True)
exec(open(f'{ROOT}/blender/place_lib.py').read()); exec(open(f'{ROOT}/blender/place_kit.py').read()); TOP = 40.
g = np.random.default_rng(6); MAP = json.load(open(ROOT + '/maps/bab_marrakech.json')); MAPS = MAP['ways']; way = {w['id']: np.array([loc(p) for p in w['pts']]) for w in MAPS}
def ccw(p): p = np.asarray(p, float); p = p[:-1] if np.hypot(*(p[0] - p[-1])) < .01 else p; return p if area(p) > 0 else p[::-1]
def part(f, a, b): s = open(f'{ROOT}/blender/{f}').read(); i = s.index(a); return s[i:s.index(b, i)]      # borrow one section of another place's script
ST, WL, PEEL, LOZ, FRZ, STAR, CARV, MET, LB, W, CLO, SH = [Buf() for _ in range(12)]; exec(part('market.py', '# ------------------------------------------------ drawing on a wall plane', 'CB = [('))
sc = lambda: (1, 0, float(g.uniform(.85, 1)))
# ------------------------------------------------ blocks of masonry with string courses
def block(B, x0, x1, y0, y1, h, bands=(), skip=(), cap=.10, out=.09):      # skip: sides not drawn ('n' street, 's' medina, 'e' +x, 'w' -x)
    c = sc(); q = dict(n=((x1, y1), (x0, y1)), s=((x0, y0), (x1, y0)), w=((x0, y1), (x0, y0)), e=((x1, y0), (x1, y1)))
    for k, (a, b) in q.items():
        if k in skip: continue
        S = Side(a, b); u0 = g.uniform(0, 3); B.poly([S.p(0, 0), S.p(S.l, 0), S.p(S.l, h), S.p(0, h)], [(u0, 0), (u0 + S.l, 0), (u0 + S.l, h), (u0, h)], c)
        for z in bands: z0, z1 = z - .09, z + .09; e = out; S.box(ST, -e, S.l + e, z0, z1, 0, e, (1, 0, .9)); S.box(ST, -.04, S.l + .04, z1, z1 + .05, 0, .04, (1, 0, .8))
        S.box(ST, -.05, S.l + .05, h - cap, h, 0, .05, (1, 0, .9))
    B.flat([np.array([(x0 - .05, y0 - .05), (x1 + .05, y0 - .05), (x1 + .05, y1 + .05), (x0 - .05, y1 + .05)])], h, (1, 0, .7))
TX0, TX1, TY, HT, HG = 3.3, 8.0, 3.5, 12.8, 12.0      # towers, gate block
for sg in (-1, 1): x0, x1 = sorted((sg * TX0, sg * TX1)); block(ST, x0, x1, -3.6, TY, HT, (8.05, 11.0, 12.0), cap=.12)
block(WL, 0, 0, 0, 0, 0) if 0 else None
# ------------------------------------------------ the carved face between the towers
GY = .9; S = Side((TX0, GY), (-TX0, GY)); m = TX0; ZC, RI, RO, RS = 4.55, 2.15, 2.88, 3.20
arch = horseshoe(m, 1.86, RI, ZC, 24, .10, 44); AP = Polygon(arch); up = sbox(-9, 3.55, 99, 99); ro = Polygon(horseshoe(m, RO, RO + .001, ZC, 24, .12, 44))
face = sbox(0, 0, S.l, HG); pane(S, ST, sbox(0, 0, S.l, 7.86).difference(ro.intersection(up)).difference(AP).difference(sbox(0, 3.55, S.l, 7.86)), 0)
pane(S, CARV, sbox(.16, 3.55, S.l - .16, 7.86).difference(ro), .0, (1, 0, .9)); pane(S, ST, ro.intersection(up).difference(AP), .10, (1, 0, .95))
A_ = np.radians(np.linspace(204, -24, 30))      # the plain stone ring, cut in wedges
for a, b in zip(A_, A_[1:]): e = (a - b) * .05; f = lambda r, t: (m + r * math.cos(t), ZC + r * math.sin(t) + .11 * max(0, math.sin(t)) ** 6); pane(S, ST, Polygon([f(RI + .02, b + e), f(RO - .03, b + e), f(RO - .03, a - e), f(RI + .02, a - e)]), .125, (1, 0, float(g.uniform(.7, 1))))
def relief(q, d0, d1, c=(1, 0, .9), B=None):      # a flat shape standing out of the wall
    B = B or ST; pane(S, B, q, d1, c)
    for r in rings(q):
        r = np.array(r.exterior.coords); r = r if Polygon(r).exterior.is_ccw else r[::-1]
        for a, b in zip(r, r[1:]): B.poly([S.p(*a, d0), S.p(*b, d0), S.p(*b, d1), S.p(*a, d1)], [(0, 0), (.1, 0), (.1, .1), (0, .1)], c)
for row, (R_, n, r1, r0, d) in enumerate(((RO + .13, 23, .19, .12, .13), (RO + .30, 24, .17, .10, .09))):      # two rows of interlaced lobes round the ring
    for t in np.radians(np.linspace(196, -16, n) + (0 if row else 0)):
        c = np.array((m + R_ * math.cos(t), ZC + R_ * math.sin(t) + .12 * max(0, math.sin(t)) ** 6)); q = Point(*c).buffer(r1, 7).difference(Point(*c).buffer(r0, 7)); o = Point(m, ZC).buffer(R_ - .06, 24); q = q.difference(o); q.area > 0 and relief(q, 0, d); relief(Point(*(c + .02 * (c - (m, ZC)) / R_)).buffer(.045, 4), 0, d * .8)
for sg in (-1, 1):      # the scroll at each foot of the lobes
    c = np.array((m + sg * (RO + .12), 3.62)); L_ = [c + (-sg * (.02 + .030 * t) * math.cos(t + .6), (.02 + .030 * t) * math.sin(t + .6)) for t in np.linspace(0, 6.2, 26)]; relief(LineString(L_).buffer(.040, 3), 0, .13); S.box(ST, *sorted((m + sg * 1.88, m + sg * TX0 - sg * .02)), 3.28, 3.42, 0, .15); S.box(ST, *sorted((m + sg * 1.86, m + sg * TX0 - sg * .02)), 3.42, 3.50, 0, .20)
reveal(S, ST, [p for p in arch], .10, -4.5, (1, 0, .75))
for z0, z1, B, d in ((7.86, 9.04, STAR, .02), (9.12, 10.5, LOZ, .02), (10.58, 11.52, FRZ, .02)):
    q = sbox(.16, z0, S.l - .16, z1)
    if B is FRZ: B.poly([S.p(.16, z0, d), S.p(S.l - .16, z0, d), S.p(S.l - .16, z1, d), S.p(.16, z1, d)], [(0, 0), (S.l - .32, 0), (S.l - .32, 1), (0, 1)])
    else: pane(S, B, q, d)
for z in (7.86, 9.08, 10.54, 11.56): S.box(ST, 0, S.l, z - .055, z + .055, 0, .11, (1, 0, .9)); S.box(ST, 0, S.l, z - .02, z + .02, .11, .135, (1, 0, .85))
S.quad(ST, 0, S.l, 11.6, HG, .03); S.box(ST, 0, S.l, HG - .16, HG, 0, .13)
for x in (.0, S.l - .16): S.box(ST, x, x + .16, 3.5, 11.56, 0, .09)
for sg in (-1, 1):      # small engaged columns at the top corners
    c = S.p(m + sg * (TX0 - .20), 0, .16)[:2]; lathe(ST, c, [(.0, 10.4), (.10, 10.4), (.10, 10.5), (.065, 10.56), (.065, 11.2), (.11, 11.3), (.11, 11.42), (0, 11.42)], 12)
ST.flat([np.array([(-TX0, -3.6), (TX0, -3.6), (TX0, GY + .1), (-TX0, GY + .1)])], HG, (1, 0, .7)); T = Side((-TX0, -3.6), (TX0, -3.6)); pane(T, ST, sbox(0, 0, T.l, HG).difference(AP), 0); T.box(ST, 0, T.l, 11.4, 11.6, 0, .1)
for sg in (-1, 1): x = sg * 1.86; T = Side((x, GY - .2), (x, -3.5)) if sg > 0 else Side((x, -3.5), (x, GY - .2)); T.quad(ST, 0, T.l, 0, 3.0, .004, (1, 0, .7))
# ------------------------------------------------ the rampart, plain plaster over old stone, with bastions edged in stone
HW, HB = 10.4, 10.8; X0, X1 = -168., 176.; BAST = [15.6 + 34 * k for k in range(5)]; BAST = BAST + [-b - 8 for b in BAST]; BAST = [b for b in BAST if X0 < b < X1 - 9]; BY = 3.2; cuts = sorted([X0, X1, -TX1, TX1, *BAST, *[b + 8 for b in BAST]])
for x0, x1 in zip(cuts, cuts[1:]):
    if x0 == -TX1 or x1 - x0 < .1: continue
    if x0 in BAST:
        block(WL, x0, x1, -1.8, BY, HB, (HB - 1.35,))
        for x in (x0, x1):      # quoins on both faces of each corner
            sg = 1 if x == x0 else -1; F_ = Side((x1, BY), (x0, BY)); s0 = 0 if sg < 0 else x1 - x0 - .9; F_.box(ST, s0, s0 + .9, 0, HB, 0, .035, sc()); G_ = Side((x, BY), (x, -1)) if sg > 0 else Side((x, -1), (x, BY)); s0 = 0 if sg > 0 else G_.l - .9; G_.box(ST, s0, s0 + .9, 0, HB, 0, .035, sc())
        F_ = Side((x1, BY), (x0, BY)); peel(F_, 1.1, 6.9, .4, HB - 1.8, 5, 0)
    else: block(WL, x0, x1, -1.8, 0, HW, (HW - 1.4,), skip=('e', 'w')); F_ = Side((x1, 0), (x0, 0)); peel(F_, .3, F_.l - .3, .3, HW - 1.6, max(2, int(F_.l / 2.2)), 0)
B = Buf()      # long lamps under the string courses, spouts, the lantern in the arch
def strip(S, x, z, d): S.box(MET, x - .55, x + .55, z - .05, z + .03, d + .10, d + .24, (1, 0, .5)); S.box(LB, x - .52, x + .52, z - .065, z - .05, d + .12, d + .22); [S.box(MET, x + e, x + e + .04, z - .02, z + .02, d, d + .12) for e in (-.4, .36)]
for sg in (-1, 1):
    F_ = Side((sg * 5.65 + 2.35, TY), (sg * 5.65 - 2.35, TY)); strip(F_, 2.35, 7.86, 0); [F_.box(ST, 2.25, 2.45, z, z + .22, 0, .30 - .03 * k, (1, 0, .8)) or F_.box(ST, 2.28, 2.42, z - .10, z, 0, .18, (1, 0, .8)) for k, z in enumerate((11.32, 12.25))]
F_ = Side((15.6, 0), (8., 0)); strip(F_, 3.8, 8.85, 0); F_ = Side((-8., 0), (-15.6, 0)); strip(F_, 3.8, 8.85, 0)
tube(MET, [(0, .2, 6.9), (0, .2, 5.95)], .012, 6); lathe(MET, (0, .2), [(.02, 5.98), (.06, 5.93), (.24, 5.72), (.27, 5.68), (.25, 5.66)], 8); lathe(LB, (0, .2), [(.23, 5.66), (.15, 5.08), (.0, 5.06)], 8); [tube(MET, [(.24 * math.cos(a), .2 + .24 * math.sin(a), 5.67), (.16 * math.cos(a), .2 + .16 * math.sin(a), 5.06)], .012, 5) for a in np.arange(8) * math.pi / 4]; lathe(MET, (0, .2), [(.17, 5.08), (.17, 5.03), (.05, 4.95), (0, 4.88)], 8); lamp(0, -1.2, 4.8, 260, 9, (1, .82, .6))
WALLF = unary_union([sbox(X0, -1.8, X1, 0), *[sbox(b, -1.8, b + 8, BY) for b in BAST], sbox(-TX1, -3.6, -TX0, TY), sbox(TX0, -3.6, TX1, TY), sbox(-TX0, -3.6, -1.86, GY), sbox(1.86, -3.6, TX0, GY)])
exec(open(f'{ROOT}/blender/gate_market.py').read()); exec(open(f'{ROOT}/blender/gate_street.py').read())
for n_, b, m_, s_ in (('Stone', ST, 'M_BabStone', 0), ('Plaster', WL, 'M_BabPlaster', 0), ('PlasterEdge', W, 'M_BabPlaster', 0), ('Peel', PEEL, 'M_BabPeel', 0), ('Lozenge', LOZ, 'M_BabLozenge', 0), ('Frieze', FRZ, 'M_BabFrieze', 0), ('Star', STAR, 'M_BabStar', 0), ('Carved', CARV, 'M_BabCarved', 0), ('Metal', MET, 'M_FencePaint', .8), ('LampGlass', LB, 'M_LampLens', .8)): emit(n_, b, m_, s_)
pieces('Bab', ['Stone', 'Plaster', 'PlasterEdge', 'Peel', 'Lozenge', 'Frieze', 'Star', 'Carved', 'Metal', 'LampGlass'], 24., False); pieces('Town', TOWN, 40., False); pieces('Ext', EXT, 60., False)
finish()

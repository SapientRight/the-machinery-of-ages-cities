"""Builds tall towers from an interior plate, an outline, a facade skin and a relief function."""
from metropolis_lib import *
import metropolis_plates as plates

SPECS = {'A': (20, 18, 5, 5, plates.LOBBY_A, plates.MEZZ_A), 'B': (24, 24, 7, 8, plates.LOBBY_B, plates.MEZZ_B), 'C': (16, 18, 3, 5, plates.LOBBY_C, plates.MEZZ_C)}


class Design:
    """W, D footprint; at = north-west corner of the plate's interior; mask = outline of the outer wall."""

    def __init__(self, w, d, plate, at, mask, skin, relief=None, corewall=T + 'light_gray_concrete', **pal):
        self.w, self.d, self.at, self.mask, self.skin, self.relief, self.corewall, self.pal = w, d, at, mask, skin, relief, corewall, pal
        self.iw, self.id, self.cx, self.cz, self.lobby_text, self.mezz_text = SPECS[plate]
        self.core = at[0] + self.cx, at[1] + self.cz

    def storey(self, text, seed, below=4, up=True, h=4, mask=None, skin=None, relief='own', slab=True, wc=True, part=None, top=False, **pal):
        p = part or Tower(self.w, h, self.d)
        mask = mask or self.mask
        p.core(*self.core, 0, h, up, below, wall=self.corewall, wc=wc, seed=seed, top=top)
        p.shell(0, h, mask, skin or self.skin, T + 'concrete' if slab else None)
        if text:
            p.plan(0, text, seed, h, at=self.at, clip=mask - edge(mask), **{**self.pal, **pal})
        r = self.relief if relief == 'own' else relief
        if r:
            trim(p, 0, h, mask, r, corners=True)
        return p

    def base(self, seed, skin, relief=None, doors=3, sign=None, canopy=T + 'gray_concrete', back=True, mask=None, **pal):
        """Two storeys: lobby with a gallery above it."""
        mask = mask or self.mask
        low = self.storey(self.lobby_text, seed + 'lobby', None, skin=skin, relief=None, mask=mask, live=M + 'polished_andesite', hall=M + 'smooth_stone', **pal)
        high = self.storey(self.mezz_text, seed + 'mezz', 4, skin=lambda x, y, z, s, u: skin(x, y + 4, z, s, u), relief=None, mask=mask, slab=False, hall=M + 'smooth_stone', **pal)
        p = stack(low, high)
        if relief:
            trim(p, 0, 8, mask, relief, corners=True)
        z0, z1 = min(z for x, z in mask), max(z for x, z in mask)
        mid = self.w // 2 - 1
        for side, z in (('north', z0),) + ((('south', z1),) if back else ()):
            reach = range(0, z + 1) if side == 'north' else range(z, self.d)
            spots = [mid, mid + 1] + ([mid - 4, mid + 5] if doors > 2 and side == 'north' else [])
            for x in spots:
                for zz in reach:
                    p.fill(x, 1, zz, x, 2, zz, None)
                    p.set(x, 0, zz, T + 'concrete')
                    p.rooms.setdefault(0, set()).add((x, zz))
                p.door(x, 1, z, 'south' if side == 'north' else 'north', C + 'framed_glass_door', hinge='left' if x % 2 == mid % 2 else 'right', open_=x % 3 == 0)
            if canopy and side == 'north' and z > 0:
                for x in range(mid - 6, mid + 8):
                    for zz in range(0, z):
                        if p.get(x, 4, zz) is None:
                            p.set(x, 4, zz, slab(canopy, 'bottom'))
                if sign:
                    p.fill(mid - 4, 5, 0, mid + 5, 5, 0, sign)
        return p

    def crown(self, storeys, top_h=6, house=None, parapet=T + 'light_gray_concrete', floor=T + 'gray_concrete', deco=None, seed='crown'):
        """Roof part: storeys = [(mask, kind or plan, skin, relief)], then an open roof with the head of the stairs."""
        out, below = [], 4
        for i, (mask, kind, skin, relief) in enumerate(storeys):
            text = kind if '\n' in kind else self.perimeter(mask, kind)
            out.append(self.storey(text, f'{seed}{i}', below, mask=mask, skin=skin, relief=relief or None, wc='\n' in kind))
        mask = storeys[-1][0] if storeys else self.mask
        p = Tower(self.w, top_h, self.d)
        p.core(*self.core, 0, 4, False, 4, wall=house or self.corewall, wc=False, lift=False, top=True, seed=seed)
        cx, cz = self.core
        p.fill(cx, 4, cz, cx + 8, 4, cz + 7, slab(T + 'gray_concrete', 'top')) if top_h > 4 else None
        keep = rect(cx, cz, cx + 8, cz + 7)
        p.roof_slab(0, mask, floor)
        p.rooms[0] -= keep - {(cx + 3, cz + 1)}
        for x, z in edge(mask) - keep:
            p.set(x, 1, z, parapet)
        out.append(p)
        whole = stack(*out)
        # outlines that step back leave terraces
        y = 0
        previous = self.mask
        for s in out[:-1]:
            m = storeys[y // 4][0]
            for x, z in previous - m:
                whole.put(x, y, z, floor)
            for x, z in edge(previous) - m:
                whole.put(x, y + 1, z, parapet)
            previous, y = m, y + 4
        if deco:
            deco(whole, y)
        return whole

    KINDS = {'lounge': 'pSS.a.LCT..h.aS.p-.W.', 'desks': 'PH.PH.f.HP.p.', 'dining': 'TC.CT.p.', 'plant': '1.11..1.x.11.', 'camp': 'mm.x.z.g.QQ.l.', 'club': '--W.SS.a.p.L.'}

    def perimeter(self, mask, kind):
        """Simple storey for the narrow top: things along the wall, a free walkway round the core."""
        inside = mask - edge(mask)
        rim = {c for c in edge(inside)}
        cx, cz = self.core
        core = rect(cx, cz, cx + 8, cz + 7)
        near = grow(core)
        pattern, rows, n = self.KINDS[kind], [], 0
        ox, oz = self.at
        chars = {}
        for x, z in sorted(rim, key=lambda c: (c[1] > cz + 3, c[0] if c[1] <= cz + 3 else -c[0], c[1])):
            if (x, z) not in near and (x, z) not in core:
                k = pattern[n % len(pattern)]
                chars[x, z] = '.' if k == 'm' else k
                n += 1
        for z in range(oz, oz + self.id):
            rows.append(''.join('*' if (x, z) in core else chars.get((x, z), '.') for x in range(ox, ox + self.iw)))
        return '\n'.join(rows)


def spire(p, x, z, y, block=T + 'white_concrete', thin=T + 'white_concrete_wall', steps=(3, 5)):
    """Mast in three thicknesses up to the top of the part."""
    a, b = steps
    p.fill(x - 1, y, z - 1, x + 1, min(p.h - 1, y + a - 1), z + 1, block)
    p.fill(x, y + a, z, x, min(p.h - 1, y + a + b - 1), z, block)
    if y + a + b < p.h:
        p.fill(x, y + a + b, z, x, p.h - 1, z, thin)


def helipad(p, x, y, z, r=4):
    """Round deck with an H, centred on x, z."""
    for cx, cz in disc(x, z, r + .4):
        d = ((cx - x) ** 2 + (cz - z) ** 2) ** .5
        white = d > r - .6 or abs(cx - x) == 1 and abs(cz - z) <= 1 or cx == x and cz == z
        p.set(cx, y, cz, T + ('white' if white else 'gray') + '_concrete')

"""
meshkit: tiny blockout toolkit for Prism Isles levels.

Builds levels from simple primitives (boxes, ramps, gable roofs, cylinders,
spiral ramps) and writes SM64 decomp C files in the same layout Fast64 uses:
vertex-coloured display lists (baked directional shading, classic N64 look),
collision with surface types, and water boxes.

This is a blockout tool: geometry is meant to be replaced or refined in
Blender/Fast64 during the art pass, while object placement and collision
proportions carry over.
"""

import math

# Light direction for baked vertex shading (normalised), from upper left/front.
_L = (-0.45, 0.80, 0.40)
_l = math.sqrt(sum(c * c for c in _L))
LIGHT = tuple(c / _l for c in _L)

MAX_EDGE = 1600  # subdivide big quads so no triangle edge exceeds this (N64 clipping)


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _norm(v):
    l = math.sqrt(v[0] ** 2 + v[1] ** 2 + v[2] ** 2)
    if l == 0:
        return (0.0, 1.0, 0.0)
    return (v[0] / l, v[1] / l, v[2] / l)


def _lerp(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


class Mesh:
    """Collects visual triangles per layer and collision triangles per surface."""

    def __init__(self):
        self.vis = {"opaque": [], "water": []}   # list of (p0,p1,p2,c0,c1,c2)
        self.col = {}                           # surface -> list of (p0,p1,p2)

    # ---- low level -------------------------------------------------------
    def tri(self, p0, p1, p2, color, surface="SURFACE_DEFAULT", visible=True,
            collide=True, layer="opaque", alpha=255, shade=True):
        p0, p1, p2 = [tuple(int(round(c)) for c in p) for p in (p0, p1, p2)]
        n = _norm(_cross(_sub(p1, p0), _sub(p2, p0)))
        if n == (0.0, 1.0, 0.0) and p0 == p1:
            return
        if visible:
            if shade:
                d = max(0.0, n[0] * LIGHT[0] + n[1] * LIGHT[1] + n[2] * LIGHT[2])
                k = 0.50 + 0.50 * d
            else:
                k = 1.0
            c = tuple(min(255, int(ch * k)) for ch in color) + (alpha,)
            self.vis[layer].append((p0, p1, p2, c, c, c))
        if collide:
            self.col.setdefault(surface, []).append((p0, p1, p2))

    def quad(self, a, b, c, d, color, **kw):
        """Quad a-b-c-d counter-clockwise when seen from the front."""
        # subdivide long quads
        la = max(math.dist(a, b), math.dist(d, c))
        lb = max(math.dist(b, c), math.dist(a, d))
        nu = max(1, int(math.ceil(la / MAX_EDGE)))
        nv = max(1, int(math.ceil(lb / MAX_EDGE)))
        for i in range(nu):
            for j in range(nv):
                u0, u1 = i / nu, (i + 1) / nu
                v0, v1 = j / nv, (j + 1) / nv

                def P(u, v):
                    ab = _lerp(a, b, u)
                    dc = _lerp(d, c, u)
                    return _lerp(ab, dc, v)

                q0, q1, q2, q3 = P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)
                self.tri(q0, q1, q2, color, **kw)
                self.tri(q0, q2, q3, color, **kw)

    # ---- primitives ------------------------------------------------------
    def box(self, x0, x1, y0, y1, z0, z1, side, top=None, bottom=False,
            surface="SURFACE_DEFAULT", wall_surface=None, visible=True, collide=True,
            sides="nsew"):
        top = top or side
        ws = wall_surface or surface
        kw = dict(visible=visible, collide=collide)
        # top (+y)
        self.quad((x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0), top, surface=surface, **kw)
        if bottom:
            self.quad((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), side, surface=ws, **kw)
        if "s" in sides:  # +z face
            self.quad((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), side, surface=ws, **kw)
        if "n" in sides:  # -z face
            self.quad((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0), side, surface=ws, **kw)
        if "e" in sides:  # +x face
            self.quad((x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1), side, surface=ws, **kw)
        if "w" in sides:  # -x face
            self.quad((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0), side, surface=ws, **kw)

    def ramp(self, x0, x1, z0, z1, y_bottom, y_start, y_end, axis, side, top=None,
             surface="SURFACE_NOT_SLIPPERY"):
        """Solid ramp. axis 'z+' rises from z0 to z1, 'z-' from z1 to z0,
        'x+' from x0 to x1, 'x-' from x1 to x0."""
        top = top or side
        yb = y_bottom
        if axis in ("z+", "z-"):
            ya, yc = (y_start, y_end) if axis == "z+" else (y_end, y_start)  # ya at z0, yc at z1
            self.quad((x0, ya, z0), (x0, yc, z1), (x1, yc, z1), (x1, ya, z0), top, surface=surface)
            # flip winding check: top must face up -> order a(x0,z0) b(x0,z1) c(x1,z1) d(x1,z0)
            self.quad((x0, yb, z1), (x1, yb, z1), (x1, yc, z1), (x0, yc, z1), side)  # s
            self.quad((x1, yb, z0), (x0, yb, z0), (x0, ya, z0), (x1, ya, z0), side)  # n
            self.quad((x1, yb, z1), (x1, yb, z0), (x1, ya, z0), (x1, yc, z1), side)  # e
            self.quad((x0, yb, z0), (x0, yb, z1), (x0, yc, z1), (x0, ya, z0), side)  # w
        else:
            ya, yc = (y_start, y_end) if axis == "x+" else (y_end, y_start)  # ya at x0, yc at x1
            self.quad((x0, ya, z1), (x1, yc, z1), (x1, yc, z0), (x0, ya, z0), top, surface=surface)
            self.quad((x0, yb, z1), (x1, yb, z1), (x1, yc, z1), (x0, ya, z1), side)  # s
            self.quad((x1, yb, z0), (x0, yb, z0), (x0, ya, z0), (x1, yc, z0), side)  # n
            self.quad((x1, yb, z1), (x1, yb, z0), (x1, yc, z0), (x1, yc, z1), side)  # e
            self.quad((x0, yb, z0), (x0, yb, z1), (x0, ya, z1), (x0, ya, z0), side)  # w

    def gable_roof(self, x0, x1, z0, z1, y, h, color, gable_color, overhang=40):
        """Roof with its ridge along x, sitting on y, ridge at y+h."""
        x0 -= overhang; x1 += overhang; z0 -= overhang; z1 += overhang
        zm = (z0 + z1) / 2
        self.quad((x0, y, z1), (x1, y, z1), (x1, y + h, zm), (x0, y + h, zm), color, surface="SURFACE_NOT_SLIPPERY")
        self.quad((x1, y, z0), (x0, y, z0), (x0, y + h, zm), (x1, y + h, zm), color, surface="SURFACE_NOT_SLIPPERY")
        self.tri((x1, y, z1), (x1, y, z0), (x1, y + h, zm), gable_color)
        self.tri((x0, y, z0), (x0, y, z1), (x0, y + h, zm), gable_color)
        # underside of the overhang is visual only
        self.quad((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1), gable_color, collide=False)

    def cylinder(self, cx, cz, r, y0, y1, n, side, top=None, cap_top=True,
                 surface="SURFACE_DEFAULT", collide=True):
        top = top or side
        pts = [(cx + r * math.cos(2 * math.pi * i / n), cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
        for i in range(n):
            ax, az = pts[i]
            bx, bz = pts[(i + 1) % n]
            self.quad((bx, y0, bz), (ax, y0, az), (ax, y1, az), (bx, y1, bz), side, surface=surface, collide=collide)
            if cap_top:
                self.tri((cx, y1, cz), (bx, y1, bz), (ax, y1, az), top, surface=surface, collide=collide)

    def cone(self, cx, cz, r, y0, y1, n, color):
        pts = [(cx + r * math.cos(2 * math.pi * i / n), cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
        for i in range(n):
            ax, az = pts[i]
            bx, bz = pts[(i + 1) % n]
            self.tri((bx, y0, bz), (ax, y0, az), (cx, y1, cz), color)

    def spiral(self, cx, cz, r_in, r_out, y_start, y_end, turns, segs_per_turn, thick,
               top, side, a0=0.0, surface="SURFACE_NOT_SLIPPERY"):
        n = int(turns * segs_per_turn)
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            a_0 = a0 + 2 * math.pi * turns * t0
            a_1 = a0 + 2 * math.pi * turns * t1
            ya = y_start + (y_end - y_start) * t0
            yb = y_start + (y_end - y_start) * t1

            def p(r, a, y):
                return (cx + r * math.cos(a), y, cz + r * math.sin(a))
            # top surface (angles increase clockwise when seen from above in this
            # coordinate system, so order inner->outer accordingly)
            self.quad(p(r_in, a_0, ya), p(r_in, a_1, yb), p(r_out, a_1, yb), p(r_out, a_0, ya), top, surface=surface)
            # outer rim
            self.quad(p(r_out, a_0, ya - thick), p(r_out, a_0, ya), p(r_out, a_1, yb), p(r_out, a_1, yb - thick), side)
            # underside (visual only, lets Mario jump up through from below)
            self.quad(p(r_out, a_0, ya - thick), p(r_out, a_1, yb - thick), p(r_in, a_1, yb - thick), p(r_in, a_0, ya - thick), side, collide=False)

    def water_plane(self, x0, x1, z0, z1, y, color, alpha):
        self.quad((x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0), color, layer="water",
                  alpha=alpha, collide=False, shade=False)


# ---------------------------------------------------------------------------
# C writers
# ---------------------------------------------------------------------------

def write_model(mesh, prefix, path):
    out = []
    externs = []
    dls = {}
    for layer, tris in mesh.vis.items():
        if not tris:
            continue
        name = f"{prefix}_dl_{layer}"
        batches = []
        cur_v, cur_t, index = [], [], {}
        for (p0, p1, p2, c0, c1, c2) in tris:
            need = [(p0, c0), (p1, c1), (p2, c2)]
            new = [k for k in need if k not in index]
            if len(cur_v) + len(set(new)) > 30:
                batches.append((cur_v, cur_t))
                cur_v, cur_t, index = [], [], {}
            ids = []
            for k in need:
                if k not in index:
                    index[k] = len(cur_v)
                    cur_v.append(k)
                ids.append(index[k])
            cur_t.append(tuple(ids))
        if cur_v:
            batches.append((cur_v, cur_t))
        total_v = sum(len(b[0]) for b in batches)
        out.append(f"Vtx {name}_vtx[{total_v}] = {{")
        for vs, _ in batches:
            for (p, c) in vs:
                out.append(f"\t{{{{ {{{p[0]}, {p[1]}, {p[2]}}}, 0, {{0, 0}}, {{{c[0]}, {c[1]}, {c[2]}, {c[3]}}} }}}},")
        out.append("};\n")
        externs.append(f"extern Vtx {name}_vtx[{total_v}];")
        out.append(f"Gfx {name}_tri[] = {{")
        off = 0
        for vs, ts in batches:
            out.append(f"\tgsSPVertex({name}_vtx + {off}, {len(vs)}, 0),")
            i = 0
            while i < len(ts):
                if i + 1 < len(ts):
                    a, b = ts[i], ts[i + 1]
                    out.append(f"\tgsSP2Triangles({a[0]}, {a[1]}, {a[2]}, 0, {b[0]}, {b[1]}, {b[2]}, 0),")
                    i += 2
                else:
                    a = ts[i]
                    out.append(f"\tgsSP1Triangle({a[0]}, {a[1]}, {a[2]}, 0),")
                    i += 1
            off += len(vs)
        out.append("\tgsSPEndDisplayList(),\n};\n")
        externs.append(f"extern Gfx {name}_tri[];")
        dls[layer] = (name, total_v, sum(len(b[1]) for b in batches))

    # materials: vertex colour, no lighting, no texture
    out.append(f"Gfx mat_{prefix}_vertex_color[] = {{")
    out.append("\tgsDPPipeSync(),")
    out.append("\tgsDPSetCombineLERP(0, 0, 0, SHADE, 0, 0, 0, ENVIRONMENT, 0, 0, 0, SHADE, 0, 0, 0, ENVIRONMENT),")
    out.append("\tgsSPGeometryMode(G_LIGHTING, 0),")
    out.append("\tgsSPTexture(65535, 65535, 0, 0, 0),")
    out.append("\tgsDPSetEnvColor(255, 255, 255, 255),")
    out.append("\tgsSPEndDisplayList(),\n};\n")
    out.append(f"Gfx mat_{prefix}_water[] = {{")
    out.append("\tgsDPPipeSync(),")
    out.append("\tgsDPSetCombineLERP(0, 0, 0, SHADE, 0, 0, 0, SHADE, 0, 0, 0, SHADE, 0, 0, 0, SHADE),")
    out.append("\tgsSPGeometryMode(G_LIGHTING | G_CULL_BACK, 0),")
    out.append("\tgsSPTexture(65535, 65535, 0, 0, 0),")
    out.append("\tgsSPEndDisplayList(),\n};\n")
    out.append(f"Gfx mat_revert_{prefix}_water[] = {{")
    out.append("\tgsDPPipeSync(),")
    out.append("\tgsSPGeometryMode(0, G_CULL_BACK),")
    out.append("\tgsSPEndDisplayList(),\n};\n")
    externs += [f"extern Gfx mat_{prefix}_vertex_color[];", f"extern Gfx mat_{prefix}_water[];",
                f"extern Gfx mat_revert_{prefix}_water[];"]

    for layer, (name, _, _) in dls.items():
        mat = f"mat_{prefix}_water" if layer == "water" else f"mat_{prefix}_vertex_color"
        out.append(f"Gfx {name}[] = {{")
        out.append(f"\tgsSPDisplayList({mat}),")
        out.append(f"\tgsSPDisplayList({name}_tri),")
        if layer == "water":
            out.append(f"\tgsSPDisplayList(mat_revert_{prefix}_water),")
        out.append(f"\tgsSPDisplayList({prefix}_dl_material_revert_render_settings),")
        out.append("\tgsSPEndDisplayList(),\n};\n")
        externs.append(f"extern Gfx {name}[];")

    out.insert(0, f"Gfx {prefix}_dl_material_revert_render_settings[] = {{\n"
                  "\tgsDPPipeSync(),\n"
                  "\tgsSPGeometryMode(0, G_LIGHTING),\n"
                  "\tgsSPClearGeometryMode(G_TEXTURE_GEN),\n"
                  "\tgsDPSetCombineLERP(0, 0, 0, SHADE, 0, 0, 0, ENVIRONMENT, 0, 0, 0, SHADE, 0, 0, 0, ENVIRONMENT),\n"
                  "\tgsSPTexture(65535, 65535, 0, 0, 0),\n"
                  "\tgsDPSetEnvColor(255, 255, 255, 255),\n"
                  "\tgsDPSetAlphaCompare(G_AC_NONE),\n"
                  "\tgsSPEndDisplayList(),\n};\n")
    externs.insert(0, f"extern Gfx {prefix}_dl_material_revert_render_settings[];")
    with open(path, "w") as f:
        f.write("// Generated by tools/levelgen. Do not edit by hand; edit the generator.\n\n")
        f.write("\n".join(out))
    return externs, dls


def write_collision(mesh, name, path, water_boxes):
    verts, index = [], {}
    groups = []
    for surf, tris in mesh.col.items():
        idx_tris = []
        for t in tris:
            ids = []
            for p in t:
                if p not in index:
                    index[p] = len(verts)
                    verts.append(p)
                ids.append(index[p])
            if len(set(ids)) == 3:
                idx_tris.append(ids)
        groups.append((surf, idx_tris))
    out = [f"const Collision {name}[] = {{", "\tCOL_INIT(),", f"\tCOL_VERTEX_INIT({len(verts)}),"]
    for p in verts:
        out.append(f"\tCOL_VERTEX({p[0]}, {p[1]}, {p[2]}),")
    ntri = 0
    for surf, tris in groups:
        out.append(f"\tCOL_TRI_INIT({surf}, {len(tris)}),")
        for t in tris:
            out.append(f"\tCOL_TRI({t[0]}, {t[1]}, {t[2]}),")
        ntri += len(tris)
    out.append("\tCOL_TRI_STOP(),")
    if water_boxes:
        out.append(f"\tCOL_WATER_BOX_INIT({len(water_boxes)}),")
        for wb in water_boxes:
            out.append("\tCOL_WATER_BOX({}, {}, {}, {}, {}, {}),".format(*wb))
    out.append("\tCOL_END()\n};")
    with open(path, "w") as f:
        f.write("// Generated by tools/levelgen. Do not edit by hand; edit the generator.\n\n")
        f.write("\n".join(out) + "\n")
    return len(verts), ntri

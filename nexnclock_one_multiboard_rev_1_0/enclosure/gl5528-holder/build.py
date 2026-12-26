"""Rebuild the Rev 1.0 GL5528 holder with Python 3 and gmsh (tested with 5.0).
All dimensions in mm. Origin: midpoint of the R5 holes on the top of the PCB.
"""
from pathlib import Path
from math import sqrt, sin, cos, radians
import gmsh as g

FLOOR = 0.4
WALL = 0.80
HEIGHT = 3.0
SHIELD = 10.0
POCKET_D = 5.50
POCKET_FLATS = 4.70
HOLE_D = 1.60
PITCH = 3.0

# Fixed reference curve for the panel-facing side of the light shield.
CX, CY = 10.5, -16.7
REFERENCE_R = 17.54
REFERENCE_HALF = 0.30
JOIN_X = 4.0
END_ANGLE = 13.5
BASE = Path(__file__).resolve().parent / "gl5528-holder-e3-04"
occ = g.model.occ


def prism(points, centres, z, height):
    """Extrude a loop of lines and circular arcs. Keys identify arc starts."""
    def pt(xy):
        return occ.addPoint(*xy, z)

    vertices = [pt(p) for p in points]
    edges = []
    for i, a in enumerate(vertices):
        b = vertices[(i + 1) % len(vertices)]
        edges.append(occ.addCircleArc(a, pt(centres[i]), b)
                     if i in centres else occ.addLine(a, b))
    face = occ.addPlaneSurface([occ.addCurveLoop(edges)])
    return next(v for v in occ.extrude([(2, face)], 0, 0, height) if v[0] == 3)


def profile():
    """Return two edges of the screen and their arc centres, left to right."""
    r = REFERENCE_R
    a = radians(END_ANGLE)
    left, right = (-CX, CY), (CX, CY)
    # Follow the lower half of the centred GL5528 pocket. Blend back
    # to each original lamp arc using an analytically tangent arc.
    neck = POCKET_D / 2 + REFERENCE_HALF
    nx = (JOIN_X - CX) / r
    ny = sqrt(1 - nx*nx)
    jy = CY + r*ny
    blend = (JOIN_X**2 + jy**2 - neck**2) / (2*(neck + JOIN_X*nx + jy*ny))
    u, v = JOIN_X - blend*nx, jy - blend*ny
    centres = [left, (-u, v), (0, 0), (u, v), right]

    def half(rad):
        k = (neck + r - rad) / (neck + blend)
        return [(CX - rad*sin(a), CY + rad*cos(a)),
                (CX + rad*nx, CY + rad*ny), (u*k, v*k)]

    def edge(rad):
        side = half(rad)
        return [(-x, y) for x, y in side] + side[::-1]

    # Freeze the pocket and panel side. Grow the screen toward the glass.
    return edge(r + REFERENCE_HALF - WALL), edge(r + REFERENCE_HALF), centres


def relieve_first_layer(result):
    """Inset bottom perimeter and flare both hole mouths on the bed side."""
    occ.synchronize()
    bottom, = [f for f in g.model.getBoundary(result, oriented=False)
               if occ.getBoundingBox(*f)[5] < 1e-5]
    edges = [tag for _, tag in g.model.getBoundary([bottom], oriented=False)]
    # 0.15 radial relief over the first 0.20 mm layer. This includes both bores.
    return occ.chamfer([result[0][1]], edges, [bottom[1]] * len(edges),
                       [0.15, 0.20] * len(edges))


def build():
    outer, inner, centres = profile()
    # The complete footprint is solid between the glass-facing curve and
    # the straight back. Only the pocket and the round lead holes are cut.
    h, r = POCKET_FLATS/2, POCKET_D/2
    back = h + WALL
    end = outer[-1][0]
    outline = outer + [(end, back), (-end, back)]
    body = prism(outline, dict(enumerate(centres)), 0, HEIGHT)
    arcs = dict(enumerate(centres))
    arcs.update(enumerate(centres[::-1], start=len(outer)))
    screen = prism(outer + inner[::-1], arcs, HEIGHT, SHIELD - HEIGHT)
    solid, _ = occ.fuse([body], [screen])
    x = sqrt(r*r - h*h)
    pocket = prism([(-x, h), (x, h), (x, -h), (-x, -h)],
                   {1: (0, 0), 3: (0, 0)}, FLOOR, HEIGHT - FLOOR + 0.1)
    holes = [(3, occ.addCylinder(cx, 0, -0.1, 0, 0, FLOOR+0.2, HOLE_D/2))
             for cx in (-PITCH/2, PITCH/2)]
    result, _ = occ.cut(solid, [pocket] + holes)
    result = relieve_first_layer(result)
    occ.synchronize()
    assert len(result) == len(g.model.getEntities(3)) == 1
    # Remove auxiliary arc centres from the exported assembly.
    unused = [v for v in g.model.getEntities(0)
              if not len(g.model.getAdjacencies(*v)[0])]
    if unused:
        occ.remove(unused)
        occ.synchronize()
    print("Volume (mm^3)", occ.getMass(*result[0]))
    step = BASE.with_suffix(".step")
    g.write(str(step))
    # OCCT 8 can leave the AP214 schema name blank. Declare it explicitly
    # for importers that require a schema, keeping the B-rep unchanged.
    data = b"".join(line.rstrip() + b"\n" for line in step.read_bytes().splitlines())
    if b"FILE_SCHEMA((''));" in data:
        assert b"'automotive_design',2000" in data
        data = data.replace(b"FILE_SCHEMA((''));",
                            b"FILE_SCHEMA(('AUTOMOTIVE_DESIGN'));")
    step.write_bytes(data)
    # Preserve the small running clearances with a fine surface mesh.
    g.option.setNumber("Mesh.MeshSizeFromCurvature", 72)
    g.option.setNumber("Mesh.MeshSizeMin", 0.055)
    g.option.setNumber("Mesh.MeshSizeMax", 0.40)
    g.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
    g.option.setNumber("Mesh.Binary", 1)
    g.model.mesh.generate(2)
    g.write(str(BASE.with_suffix(".stl")))


if __name__ == "__main__":
    g.initialize()
    try:
        g.option.setNumber("General.Terminal", 0)
        g.model.add("GL5528 holder - Ender 3")
        build()
    finally:
        g.finalize()

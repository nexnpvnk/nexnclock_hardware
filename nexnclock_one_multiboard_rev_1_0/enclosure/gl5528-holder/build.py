"""Rebuild the Rev 1.0 GL5528 holder with Python 3 and gmsh (tested with 5.0).
All dimensions in mm. Origin: midpoint of the R5 holes on the top of the PCB.
"""
from pathlib import Path
from math import sqrt, sin, cos, radians
import gmsh as g

FLOOR = 0.4
WALL = 0.6
HEIGHT = 3.0
SHIELD = 10.0
OFFSET = 1.10  # Alternate pocket position for the full CAD tube envelope
POCKET_D = 5.50
POCKET_FLATS = 4.70
HOLE_D = 1.10
PITCH = 3.0

# Arc centres relative to R5. The panel is faceted, so leave a little
# more room on the panel side than on the glass side.
CX, CY = 10.5, -16.7
GLASS_R = 17.2
GLASS_GAP = 0.04
BEND_R = 1.2
JOIN_X = 4.0
END_ANGLE = 13.5
BASE = Path(__file__).resolve().parent / "gl5528-holder"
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


def profile(offset):
    """Return two edges of the screen and their arc centres, left to right."""
    r = GLASS_R + GLASS_GAP + WALL / 2
    a = radians(END_ANGLE)
    left, right = (-CX, CY), (CX, CY)
    if offset:
        # Original shield profile for tubes matching the Altium envelope.
        d = r + BEND_R
        b = sqrt(d*d - CX*CX)
        mid = (0, CY+b)
        centres = [left, mid, right]

        def half(rad):
            return [(CX - rad*sin(a), CY + rad*cos(a)),
                    (CX * (1 - rad/d), CY + b*rad/d)]
    else:
        # Follow the lower half of the centred GL5528 pocket. Blend back
        # to each original lamp arc using an analytically tangent arc.
        neck = (POCKET_D + WALL) / 2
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

    return edge(r - WALL/2), edge(r + WALL/2), centres


def build(offset=False):
    outer, inner, centres = profile(offset)
    # The complete footprint is solid between the glass-facing curve and
    # the straight back. Only the pocket and the round lead holes are cut.
    y = OFFSET if offset else 0
    h, r = POCKET_FLATS/2, POCKET_D/2
    back = y + h + WALL
    end = outer[-1][0]
    outline = outer + [(end, back), (-end, back)]
    body = prism(outline, dict(enumerate(centres)), 0, HEIGHT)
    arcs = dict(enumerate(centres))
    arcs.update(enumerate(centres[::-1], start=len(outer)))
    screen = prism(outer + inner[::-1], arcs, HEIGHT, SHIELD - HEIGHT)
    solid, _ = occ.fuse([body], [screen])
    x = sqrt(r*r - h*h)
    pocket = prism([(-x, y+h), (x, y+h), (x, y-h), (-x, y-h)],
                   {1: (0, y), 3: (0, y)}, FLOOR, HEIGHT - FLOOR + 0.1)
    holes = [(3, occ.addCylinder(cx, 0, -0.1, 0, 0, FLOOR+0.2, HOLE_D/2))
             for cx in (-PITCH/2, PITCH/2)]
    result, _ = occ.cut(solid, [pocket] + holes)
    occ.synchronize()
    assert len(result) == len(g.model.getEntities(3)) == 1
    # Remove auxiliary arc centres from the exported assembly.
    unused = [v for v in g.model.getEntities(0)
              if not len(g.model.getAdjacencies(*v)[0])]
    if unused:
        occ.remove(unused)
        occ.synchronize()
    print("Volume (mm^3)", occ.getMass(*result[0]))
    name = BASE.with_name(BASE.name + "-offset") if offset else BASE
    step = name.with_suffix(".step")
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
    g.write(str(name.with_suffix(".stl")))


if __name__ == "__main__":
    g.initialize()
    try:
        g.option.setNumber("General.Terminal", 0)
        g.model.add("GL5528 holder")
        build()
        g.model.add("GL5528 holder - offset")
        build(offset=True)
    finally:
        g.finalize()

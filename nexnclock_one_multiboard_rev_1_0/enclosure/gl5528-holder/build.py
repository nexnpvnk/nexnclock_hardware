"""Rebuild the Rev 1.0 GL5528 holder with Python 3 and gmsh (tested with 5.0).
All dimensions in mm. Origin: midpoint of the R5 holes on the top of the PCB.
"""
from pathlib import Path
from math import sqrt, sin, cos, radians, hypot
import gmsh as g

FLOOR = 0.4
WALL = 0.6
HEIGHT = 3.0
SHIELD = 10.0
POCKET_Y = 1.10
POCKET_D = 5.50
POCKET_FLATS = 4.70
SLOT_WIDTH = 1.15
PITCH = 3.0

# Arc centres relative to R5. The panel is faceted, so leave a little
# more room on the panel side than on the glass side.
CX, CY = 10.5, -16.7
GLASS_R = 17.2
GLASS_GAP = 0.04
BEND_R = 1.2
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


def cup():
    # A true 0.6 mm offset of a disc with two flats, including the corners.
    r, h = POCKET_D / 2, POCKET_FLATS / 2
    x = sqrt(r*r - h*h)
    k = (r + WALL) / r
    y = POCKET_Y
    ring = [(-x, y+h+WALL), (x, y+h+WALL), (k*x, y+k*h),
            (k*x, y-k*h), (x, y-h-WALL), (-x, y-h-WALL),
            (-k*x, y-k*h), (-k*x, y+k*h)]
    arcs = {1: (x, y+h), 2: (0, y), 3: (x, y-h),
            5: (-x, y-h), 6: (0, y), 7: (-x, y+h)}
    outer = prism(ring, arcs, 0, HEIGHT)
    recess = prism([(-x, y+h), (x, y+h), (x, y-h), (-x, y-h)],
                   {1: (0, y), 3: (0, y)}, FLOOR, HEIGHT)
    return outer, recess


def screen():
    # Two concentric arc pairs plus a tangent reverse bend in the middle.
    r = GLASS_R + GLASS_GAP + WALL / 2
    d = r + BEND_R
    b = sqrt(d*d - CX*CX)
    mid = (0, CY+b)
    left, right = (-CX, CY), (CX, CY)
    a = radians(END_ANGLE)

    def edge(rad):
        u, v = CX - rad*sin(a), CY + rad*cos(a)
        p, q = CX * (1 - rad/d), CY + b*rad/d
        return [(-u, v), (-p, q), (p, q), (u, v)]

    loop = edge(r + WALL/2) + edge(r - WALL/2)[::-1]
    return prism(loop, {0: left, 1: mid, 2: right,
                        4: right, 5: mid, 6: left}, 0, SHIELD)


def slot(x):
    # Allow the legs to be formed back to the original hole centres.
    r = SLOT_WIDTH / 2
    y = POCKET_Y
    return prism([(x-r, 0), (x-r, y), (x, y+r), (x+r, y),
                  (x+r, 0), (x, -r)],
                 {1: (x, y), 2: (x, y), 4: (x, 0), 5: (x, 0)},
                 -0.1, FLOOR + 0.2)


def build():
    assert hypot(CX, POCKET_Y-CY) > GLASS_R + GLASS_GAP + WALL + POCKET_D/2
    outer, recess = cup()
    # Close the small crescent between the flat and the reverse bend.
    web = (3, occ.addBox(-0.94, -2.10, 0, 1.88, 0.65, HEIGHT))
    solid, _ = occ.fuse([outer], [screen(), web])
    tools = [recess, slot(-PITCH/2), slot(PITCH/2)]
    result, _ = occ.cut(solid, tools)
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
        g.model.add("GL5528 holder")
        build()
    finally:
        g.finalize()

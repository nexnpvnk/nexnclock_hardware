# GL5528 holder for R5 · Ender 3 · 0.4 mm nozzle · 0.2 mm layers

[STL for printing](gl5528-holder-e3-04.stl) · [STEP for CAD](gl5528-holder-e3-04.step) · [Cura profile](GL5528-Ender3-0.4-nozzle-0.2-layer.curaprofile)

Place the origin at the midpoint of the R5 pad pair on the front of the rev 1.0 display PCB, at (128, 32.5) in [front panel coordinates](../nexnclock-front.dxf). +Y points toward the top edge of the board and +Z toward the viewer. The straight leads pass through the floor.

The two holes have a 1.60 mm bore on the original 3 mm pitch. Their bed-side mouths open to 1.90 mm. The bottom perimeter also has a 0.15 mm relief over the first 0.20 mm of height to accommodate first-layer spread.

The pocket remains 5.50 × 4.70 mm and 2.60 mm deep. The back wall and the curved screen are 0.80 mm thick. The base is 3 mm high, including the 0.40 mm floor. The screen reaches 10 mm from the PCB.

**Check the real tubes before soldering.** The added 0.20 mm extends toward the glass. The shield clears the panel cutout but overlaps the nominal IN-12A glass in the Altium assembly by about 1.02 mm at the closest point. This design assumes smaller tubes. Dry-fit without loading the glass.

## Cura 5.11

1. Select the Creality Ender-3 / Ender-3 v2 with a 0.4 mm nozzle. Import the [Cura profile](GL5528-Ender3-0.4-nozzle-0.2-layer.curaprofile) under Preferences → Profiles → Import and select it.
2. Keep the flat base on the bed at 100% scale. Use opaque black material. Check the temperatures and cooling for your filament. The profile leaves temperatures to the selected material and printer settings.
3. Preview the first two layers for both holes and check the thin wall above the base. The profile uses a 0.20 mm first layer and regular layers, 0.40 mm line width, two walls, 100% infill, a skirt and no supports. First-layer speed is 12 mm/s, outer wall speed 16 mm/s.

![Toolpaths from the centred model](layers.png)

CuraEngine 5.11 produced 50 layers in the test slice. The floor spans two layers and the base spans 15. Each of the remaining 35 layers has a continuous loop with two passes across the shield. The illustration shows selected extrusion paths. Actual print fit depends on calibration and the tube envelopes.

To regenerate the STEP and STL files, install the Python package `gmsh==5.0.0` and run [build.py](build.py) with Python 3.

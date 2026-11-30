# Form & Field original chess designs

Four coordinated 32-piece chess design studies use the standard chess rules and board arrangement. Each includes an original six-role set, matching four-part board, seat-in tiles and an underside seam bridge. These are original, unprinted CAD prototypes with no approved retail price, stock, certification or physical print results.

- **Baoli Court** uses octagonal terraces and a stepped board border.
- **Jali Court** uses twisting ribs and a rhythmic tile border. The forms are solid, with a surface rhythm derived from general lattice architecture.
- **Monsoon Line** uses rounded, asymmetric silhouettes and flowing edges.
- **Celestial Survey** uses faceted bodies and angular, radial details.

The sources contain no imported mesh, scan, copied character, logo or existing chess-piece design. The underlying game and generic architectural influences are established ideas. `games-manifest.json` records local geometry fingerprints. A local fingerprint identifies these files and cannot establish clearance against every existing design.

## Build and inspect

Run `python -B build_games.py` from this folder to generate the four STL sets, shared bridge, mesh QA manifest and four concept catalogue records. Geometry generation and binary readback use Python’s standard library. Run `python -B render_games.py` with Pillow installed to re-create the CAD sheets from the STL coordinates. These sheets are original geometry visualizations and their colours show proposed finishes.

- `stl/` holds 24 role designs, four quadrant geometries, four tiles and one shared bridge, or 33 mesh files total.
- `previews/` shows the assembled set and the six individual silhouettes for each collection.
- `games-catalog.json` contains four original catalogue candidates. One row represents one complete set.
- `games-manifest.json` contains measured dimensions, topology checks and SHA-256 file and vertex fingerprints.

## Sample assembly

Use millimetres. Print four copies of the selected quadrant and 64 matching tile inserts, split evenly between two clearly contrasting finishes. Each quadrant is 208 × 208 mm and holds sixteen tiles on a 52 mm pitch. The four quadrants form a 416 × 416 mm board. Keep the quadrants in the same orientation so docks align across each central seam. Seat four copies of the shared bridge into the opposing underside docks before turning the board upright. Fit the tiles in checkerboard order with a light square on each player’s right.

For each of two contrasting finishes, print one king, one queen, two bishops, two knights, two rooks and eight pawns. Each piece has a shallow underside recess and a surrounding foot. No weights, magnets or fasteners are specified or included. Validate a closed, retained construction separately if ballast is needed.

Measure a single tile, bridge and two adjacent quadrants before committing to a full board. The nominal 47.24 mm tile stem sits in a 48.30 mm socket floor. Bridge tongues are 10.25 mm at their shoulder, the narrowest designed dock section is 10.60 mm, and tongue penetration is 2.77 mm into a 3.05 mm pocket. These are nominal CAD clearances. Print anisotropy, warping and finish thickness can change the fit. Trial deburring, surface contrast, piece balance, bridge wear, panel flatness and packed impact resistance.

The geometry checks cover exported coordinates, degeneracy, edge pairing and winding, positive signed volume, connectedness and bounds. Slicer behaviour, self-intersections, physical durability, finish durability and any product classification or certification still need separate review. During a sample game, ask players to identify the king, queen and rook from a seated angle without the reference sheet. Record actual print grams and time for all 32 pieces and board components, finishing, support material, setup and packaging before setting a sample price.

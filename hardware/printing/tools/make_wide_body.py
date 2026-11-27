"""Widens the body of the Sesame robot for the Quadruped Power v1.0 board.

The board (66.1 x 46.1 mm) does not fit between the two rows of hip servos of
the original body. This script cuts the internal frame, the bottom cover and
the enclosed top cover along two planes, moves the parts apart and fills the
gaps, which makes the body WIDEN mm wider without changing anything else:
the servo pockets and the walls of the cover move outwards, the display, the
switch and the screws of the bottom cover stay in the middle.

On top of that:
  - frame: four posts for the M3 mounting holes of the board
  - cover: its four screw holes, which the cut would turn into slots, are
    closed and drilled again; an opening for the USB-C port of the ESP32-S2
    mini is cut into the side wall

Needs numpy and manifold3d (pip install numpy manifold3d).

    python make_wide_body.py            # writes ../stl/quadruped-power-v1/
    python make_wide_body.py --check    # also prints the clearances

Axes of the STL files: X = length (front is -X), Y = up, Z = width.
"""

import argparse
import os

import numpy as np
import manifold3d as m3

HERE = os.path.dirname(os.path.abspath(__file__))
STL = os.path.join(HERE, '..', 'stl')
OUT = os.path.join(STL, 'quadruped-power-v1')

# ---- What is built -------------------------------------------------------

WIDEN = 18.0  # mm, half of it at each cut

# Where the parts are cut (Z). Chosen so that no hole lies on a cut, except
# the screw holes of the cover, which are repaired below.
FRAME_CUTS = (-8.4, 11.8)   # inside the battery cavity: it gets wider too
COVER_CUTS = (-13.95, 18.7)  # between the display screws and the side walls

# Above this height the side walls of the cover lean inwards. A vertical cut
# would run through them and leave a thick ledge under the roof, so from here
# on the cuts lean with the walls: COVER_LEAN is their change in Z per mm of
# height. The walls lean 0.28 mm per mm, the cuts a little more, so they stay
# 0.3 to 0.5 mm inside the walls up to the roof.
COVER_LEAN_FROM_Y = 37.6
COVER_LEAN = (0.29, -0.29)

# Screws that hold the cover on the frame: (X, Z) in the original parts.
COVER_SCREWS = [(-7.599, 18.345), (-7.599, -13.530), (62.064, 19.171), (62.064, -14.404)]
COVER_SCREW_RADIUS = 0.85   # pilot hole for M2 self-threading screws
COVER_BOSS_Y = (21.97, 25.14)

DECK_Y = 21.97              # top of the frame = bottom of the cover
COVER_INNER_Z = (-14.35, 19.0)  # inner faces of the side walls, original cover
COVER_INNER_REAR_X = 64.4

# The board: KiCad x -> X, KiCad y -> Z, component side up. The end with the
# servo headers is at the front, the battery and OLED connectors at the rear.
BOARD_SIZE = (66.1, 46.1, 1.6)
BOARD_HOLE_INSET = 3.5      # mounting holes from the edges, 3.2 mm for M3
BOARD_REAR_X = 63.0         # rear edge of the board
POST_HEIGHT = 5.0           # the solder joints need room below the board
POST_RADIUS = 2.6
POST_HOLE_RADIUS = 1.25     # M3 cuts its own thread
POST_HOLE_DEPTH = 8.0

# USB-C port of the ESP32-S2 mini, in board coordinates (KiCad): it points to
# the +y edge of the board, 28.5 mm from the front edge.
USB_X_ON_BOARD = 28.5
USB_OPENING = (14.0, 23.0)  # width (X), height above the deck (Y)

SEGMENTS = 48


# ---- STL -----------------------------------------------------------------

def load(path):
    data = open(path, 'rb').read()
    count = np.frombuffer(data, '<u4', 1, 80)[0]
    rec = np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
    tris = np.frombuffer(data, rec, count, 84)['v']
    verts, index = np.unique(tris.reshape(-1, 3), axis=0, return_inverse=True)
    part = m3.Manifold(m3.Mesh(vert_properties=verts.astype(np.float32),
                               tri_verts=index.reshape(-1, 3).astype(np.uint32)))
    if part.status() != m3.Error.NoError:
        raise SystemExit('%s: %s' % (path, part.status()))
    return part


def save(part, path, name):
    mesh = part.to_mesh()
    verts = np.asarray(mesh.vert_properties)[:, :3]
    tris = verts[np.asarray(mesh.tri_verts)]
    normals = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    length = np.linalg.norm(normals, axis=1)
    normals[length > 0] /= length[length > 0, None]
    rec = np.zeros(len(tris), np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]))
    rec['n'] = normals
    rec['v'] = tris
    with open(path, 'wb') as f:
        f.write(name.encode().ljust(80, b' '))
        f.write(np.uint32(len(tris)).tobytes())
        f.write(rec.tobytes())


# ---- Geometry ------------------------------------------------------------

def box(x, y, z):
    """Box from (min, max) per axis."""
    return m3.Manifold.cube((x[1] - x[0], y[1] - y[0], z[1] - z[0])).translate((x[0], y[0], z[0]))


def cylinder_y(x, z, y, radius):
    """Cylinder along Y at (x, z), from y[0] to y[1]."""
    c = m3.Manifold.cylinder(y[1] - y[0], radius, radius, SEGMENTS)
    return c.rotate((-90.0, 0.0, 0.0)).translate((x, y[0], z))


def shift(z, cuts):
    """How far a point of the original part moves."""
    return (z > cuts[0]) * WIDEN / 2 + (z > cuts[1]) * WIDEN / 2


def insert(part, z_cut, amount, lean=0.0, lean_from_y=0.0):
    """Cuts the part, moves everything beyond the cut by amount along Z and
    fills the gap with the cross-section of the cut.

    The cut is the plane Z = z_cut + lean * (Y - lean_from_y). A leaning cut
    is made by shearing the part until the plane is upright, and back.
    """
    overlap = 0.01  # the fill reaches into its neighbours, so they fuse

    def shear(k):
        return [[1, 0, 0, 0], [0, 1, 0, 0], [0, -k, 1, k * lean_from_y]]

    part = part.transform(shear(lean))
    kept = part.trim_by_plane((0.0, 0.0, -1.0), -z_cut)
    moved = part.trim_by_plane((0.0, 0.0, 1.0), z_cut).translate((0, 0, amount))
    fill = m3.Manifold.extrude(part.slice(z_cut), amount + 2 * overlap)
    fill = fill.translate((0, 0, z_cut - overlap))
    return m3.Manifold.batch_boolean([kept, fill, moved], m3.OpType.Add).transform(shear(-lean))


def widen(part, cuts, lean=(0.0, 0.0), lean_from_y=None):
    """Makes the part WIDEN wider: half of it at each of the two cuts.
    Above lean_from_y the cuts lean (see COVER_LEAN)."""
    half = WIDEN / 2

    def both(zone, k):
        # The far cut first, so the near one is still where it was.
        zone = insert(zone, cuts[1], half, k[1], lean_from_y or 0.0)
        return insert(zone, cuts[0], half, k[0], lean_from_y or 0.0)

    if lean_from_y is None:
        return both(part, (0.0, 0.0))

    eps = 0.01
    lower = part.trim_by_plane((0.0, -1.0, 0.0), -(lean_from_y + eps))
    upper = part.trim_by_plane((0.0, 1.0, 0.0), lean_from_y - eps)
    return both(lower, (0.0, 0.0)) + both(upper, lean)


def board_placement():
    """Corner of the board with the lowest X and Z, and the Y of its underside."""
    inner_low = COVER_INNER_Z[0]
    inner_high = COVER_INNER_Z[1] + WIDEN
    z0 = (inner_low + inner_high) / 2 - BOARD_SIZE[1] / 2
    x0 = BOARD_REAR_X - BOARD_SIZE[0]
    return x0, DECK_Y + POST_HEIGHT, z0


def board_holes():
    x0, _, z0 = board_placement()
    i = BOARD_HOLE_INSET
    return [(x0 + dx, z0 + dz) for dx in (i, BOARD_SIZE[0] - i) for dz in (i, BOARD_SIZE[1] - i)]


def make_frame():
    frame = widen(load(os.path.join(STL, 'Internal-Frame-v121.stl')), FRAME_CUTS)
    top = DECK_Y + POST_HEIGHT
    for x, z in board_holes():
        # The post starts inside the deck so that it fuses with it.
        frame += cylinder_y(x, z, (DECK_Y - 0.5, top), POST_RADIUS)
    for x, z in board_holes():
        frame -= cylinder_y(x, z, (top - POST_HOLE_DEPTH, top + 1), POST_HOLE_RADIUS)
    return frame


def make_bottom():
    return widen(load(os.path.join(STL, 'Bottom-Cover-v121.stl')), FRAME_CUTS)


def make_cover():
    cover = load(os.path.join(STL, 'top-covers', 'Top-Cover-Enclosed-v117.stl'))

    # Close the screw holes before the cut, drill them again afterwards where
    # the holes of the frame end up.
    for x, z in COVER_SCREWS:
        cover += cylinder_y(x, z, COVER_BOSS_Y, COVER_SCREW_RADIUS + 0.3)
    cover = widen(cover, COVER_CUTS, COVER_LEAN, COVER_LEAN_FROM_Y)

    # The cuts run through the blocks the rear screws go into and make them
    # longer, into the place of the posts of the board. Cut them back to
    # 3 mm from the side walls.
    boss_y = (COVER_BOSS_Y[0] - 1, COVER_BOSS_Y[1] + 0.1)
    boss_x = (56.0, COVER_INNER_REAR_X - 0.05)
    low_wall, high_wall = COVER_INNER_Z[0], COVER_INNER_Z[1] + WIDEN
    cover -= box(boss_x, boss_y, (low_wall + 3.0, low_wall + 3.0 + WIDEN / 2 + 3.0))
    cover -= box(boss_x, boss_y, (high_wall - 3.0 - WIDEN / 2 - 3.0, high_wall - 3.0))

    for x, z in COVER_SCREWS:
        cover -= cylinder_y(x, z + shift(z, FRAME_CUTS), (COVER_BOSS_Y[0] - 1, COVER_BOSS_Y[1]),
                            COVER_SCREW_RADIUS)

    # Opening for the USB-C port of the ESP, in the side wall at +Z. It
    # starts at the deck and so joins the opening for the servo cables.
    x0, _, _ = board_placement()
    x = x0 + USB_X_ON_BOARD
    wall = COVER_INNER_Z[1] + WIDEN
    cover -= box((x - USB_OPENING[0] / 2, x + USB_OPENING[0] / 2),
                 (DECK_Y - 1, DECK_Y + USB_OPENING[1]),
                 (wall - 3.5, wall + 3.5))
    return cover


# ---- Checks --------------------------------------------------------------

def report(frame, bottom, cover):
    def size(part):
        b = part.bounding_box()
        return '%.1f x %.1f x %.1f mm' % (b[3] - b[0], b[4] - b[1], b[5] - b[2])

    x0, y0, z0 = board_placement()
    board = box((x0, x0 + BOARD_SIZE[0]), (y0, y0 + BOARD_SIZE[2]), (z0, z0 + BOARD_SIZE[1]))
    # Everything on and under the board, up to the roof.
    space = box((x0, x0 + BOARD_SIZE[0]), (y0 - 2.0, y0 + 20), (z0, z0 + BOARD_SIZE[1]))

    print('frame        %s' % size(frame))
    print('bottom cover %s' % size(bottom))
    print('top cover    %s' % size(cover))
    print('board at X %.1f..%.1f, Z %.1f..%.1f, underside at Y %.1f'
          % (x0, x0 + BOARD_SIZE[0], z0, z0 + BOARD_SIZE[1], y0))
    print('holes of the board (X, Z): %s' % ', '.join('(%.1f, %.1f)' % h for h in board_holes()))
    print('overlap in mm3 (0 = fits):')
    print('  board / cover            %.2f' % (board ^ cover).volume())
    print('  board + 20 mm above / cover  %.2f' % (space ^ cover).volume())
    print('  frame / cover            %.2f' % (frame ^ cover).volume())
    print('  frame / bottom cover     %.2f' % (frame ^ bottom).volume())
    print('  board / frame            %.2f' % (board ^ frame).volume())
    print('gap board to cover       %.2f mm' % board.min_gap(cover, 10.0))


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--check', action='store_true', help='print sizes and clearances')
    args = parser.parse_args()

    frame, bottom, cover = make_frame(), make_bottom(), make_cover()
    os.makedirs(OUT, exist_ok=True)
    for part, name in ((frame, 'Internal-Frame-wide'), (bottom, 'Bottom-Cover-wide'),
                       (cover, 'Top-Cover-Enclosed-wide')):
        if part.status() != m3.Error.NoError or part.is_empty():
            raise SystemExit('%s: %s' % (name, part.status()))
        save(part, os.path.join(OUT, name + '.stl'), name)
        print('wrote %s.stl (%d triangles)' % (name, part.num_tri()))
    if args.check:
        report(frame, bottom, cover)


if __name__ == '__main__':
    main()

"""Renders the printed parts of the robot with the wide body, and the robot
put together, into ../assets/.

A small software renderer (orthographic, z-buffer, flat shading, outlines),
so that nothing but numpy and Pillow is needed:

    pip install numpy pillow
    python render_parts.py

The servos, the display and the electronics modules are not printed parts
and are not shown; the board is drawn as a plain plate.

Axes of the STL files: X = length (front is -X), Y = up, Z = width.
"""

import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
STL = os.path.join(HERE, '..', 'stl')
WIDE = os.path.join(STL, 'quadruped-power-v1')
OUT = os.path.join(HERE, '..', 'assets')

WIDEN = 18.0            # as in make_wide_body.py
CENTRE = (26.0, 2.35)   # vertical axis of the original body (X, Z)

# Board as placed by make_wide_body.py: X, Y, Z of its lowest corner, size.
BOARD = ((-3.1, 27.0, -11.7), (66.1, 1.6, 46.1))
BOARD_HOLES = [(0.4, -8.2), (0.4, 30.9), (59.5, -8.2), (59.5, 30.9)]

SHELL = (0.93, 0.91, 0.86)
FRAME = (0.20, 0.21, 0.24)
JOINT = (0.95, 0.55, 0.12)
PCB = (0.10, 0.45, 0.25)
BACKGROUND = (0.96, 0.97, 0.98)

SCALE = 2  # rendered at this multiple of the final size, then reduced


# ---- Parts ---------------------------------------------------------------

def load(path):
    data = open(path, 'rb').read()
    count = np.frombuffer(data, '<u4', 1, 80)[0]
    rec = np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
    return np.frombuffer(data, rec, count, 84)['v'].astype(np.float64)


def turned(tris):
    """Half a turn around the vertical axis of the body: front to rear."""
    out = tris.copy()
    out[:, :, 0] = 2 * CENTRE[0] - out[:, :, 0]
    out[:, :, 2] = 2 * CENTRE[1] - out[:, :, 2]
    return out


def moved(tris, dz):
    out = tris.copy()
    out[:, :, 2] += dz
    return out


def box(corner, size):
    x, y, z = corner
    dx, dy, dz = size
    p = np.array([[x, y, z], [x + dx, y, z], [x + dx, y + dy, z], [x, y + dy, z],
                  [x, y, z + dz], [x + dx, y, z + dz], [x + dx, y + dy, z + dz], [x, y + dy, z + dz]])
    quads = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (0, 4, 7, 3)]
    return np.array([[p[a], p[b], p[c]] for q in quads for a, b, c in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))])


def joints():
    """The eight joints where they sit on the wide body, lying flat as the
    STL files have them. Each file holds one joint at the front of the body;
    two joints of every kind go to the rear, turned by half a turn. Whatever
    ends up on the +Z side moves out with that side of the body.
    """
    def place(name, rear):
        tris = load(os.path.join(STL, name + '-v117.stl'))
        if rear:
            tris = turned(tris)
        return moved(tris, WIDEN if tris[:, :, 2].mean() > CENTRE[1] else 0.0)

    return [place(n, r) for n, r in (('L1', False), ('L3', False), ('R1', False), ('R3', False),
                                     ('L2', True), ('L4', True), ('R2', True), ('R4', True))]


# ---- Renderer ------------------------------------------------------------

def view_matrix(azimuth, elevation):
    """Rows: right, up, towards the camera. Azimuth turns around Y."""
    a, e = np.radians(azimuth), np.radians(elevation)
    to_camera = np.array([np.cos(e) * np.sin(a), np.sin(e), np.cos(e) * np.cos(a)])
    right = np.cross([0.0, 1.0, 0.0], to_camera)
    right /= np.linalg.norm(right)
    return np.array([right, np.cross(to_camera, right), to_camera])


def render(scene, azimuth, elevation, size, margin=0.06, extent=None):
    """scene: list of (triangles, colour). Returns a PIL image of the given size."""
    w, h = size[0] * SCALE, size[1] * SCALE
    view = view_matrix(azimuth, elevation)
    cam = [(tris @ view.T, colour) for tris, colour in scene]

    pts = np.concatenate([t.reshape(-1, 3) for t, _ in cam])
    lo, hi = (pts[:, :2].min(0), pts[:, :2].max(0)) if extent is None else extent
    zoom = min(w / (hi[0] - lo[0]), h / (hi[1] - lo[1])) * (1 - 2 * margin)
    mid = (lo + hi) / 2

    depth = np.full((h, w), -np.inf)
    image = np.empty((h, w, 3))
    image[:] = BACKGROUND
    ident = np.zeros((h, w), np.int32)
    normal_map = np.zeros((h, w, 3))

    key = np.array([-0.35, 0.75, 0.55])
    key /= np.linalg.norm(key)
    fill = np.array([0.6, 0.3, 0.75])
    fill /= np.linalg.norm(fill)

    for number, (tris, colour) in enumerate(cam, 1):
        sx = (tris[:, :, 0] - mid[0]) * zoom + w / 2
        sy = h / 2 - (tris[:, :, 1] - mid[1]) * zoom
        sz = tris[:, :, 2]
        normals = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
        length = np.linalg.norm(normals, axis=1)
        for i in np.nonzero((length > 1e-12) & (normals[:, 2] > 0))[0]:
            n = normals[i] / length[i]
            x0, x1 = int(max(np.floor(sx[i].min()), 0)), int(min(np.ceil(sx[i].max()), w - 1))
            y0, y1 = int(max(np.floor(sy[i].min()), 0)), int(min(np.ceil(sy[i].max()), h - 1))
            if x1 < x0 or y1 < y0:
                continue
            px, py = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            ax, ay, bx, by, cx, cy = sx[i][0], sy[i][0], sx[i][1], sy[i][1], sx[i][2], sy[i][2]
            det = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(det) < 1e-12:
                continue
            u = ((by - cy) * (px - cx) + (cx - bx) * (py - cy)) / det
            v = ((cy - ay) * (px - cx) + (ax - cx) * (py - cy)) / det
            t = 1 - u - v
            z = u * sz[i][0] + v * sz[i][1] + t * sz[i][2]
            window = depth[y0:y1 + 1, x0:x1 + 1]
            hit = (u >= -1e-9) & (v >= -1e-9) & (t >= -1e-9) & (z > window)
            if not hit.any():
                continue
            light = 0.34 + 0.56 * max(n @ key, 0.0) + 0.22 * max(n @ fill, 0.0)
            window[hit] = z[hit]
            image[y0:y1 + 1, x0:x1 + 1][hit] = np.clip(np.array(colour) * light, 0, 1)
            ident[y0:y1 + 1, x0:x1 + 1][hit] = number
            normal_map[y0:y1 + 1, x0:x1 + 1][hit] = n

    # Outlines: where the part, the depth or the direction of the surface jumps.
    d = np.where(np.isfinite(depth), depth, -1e6)
    edge = np.zeros((h, w), bool)
    for axis in (0, 1):
        jump = np.abs(np.diff(d, axis=axis)) > 0.9
        jump |= np.diff(ident, axis=axis) != 0
        a = normal_map.take(range(0, normal_map.shape[axis] - 1), axis=axis)
        b = normal_map.take(range(1, normal_map.shape[axis]), axis=axis)
        jump |= ((a * b).sum(-1) < 0.80) & (ident.take(range(1, ident.shape[axis]), axis=axis) > 0)
        if axis == 0:
            edge[1:, :] |= jump
            edge[:-1, :] |= jump
        else:
            edge[:, 1:] |= jump
            edge[:, :-1] |= jump
    image[edge] *= 0.35

    out = Image.fromarray((image * 255).astype(np.uint8))
    return out.resize(size, Image.LANCZOS)


def font(size):
    for name in ('arial.ttf', 'DejaVuSans.ttf', 'LiberationSans-Regular.ttf'):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def caption(image, text, size=22):
    draw = ImageDraw.Draw(image)
    draw.text((16, image.size[1] - size - 14), text, fill=(40, 44, 52), font=font(size))
    return image


def sheet(images, columns):
    w, h = images[0].size
    rows = (len(images) + columns - 1) // columns
    out = Image.new('RGB', (w * columns, h * rows), tuple(int(c * 255) for c in BACKGROUND))
    for i, image in enumerate(images):
        out.paste(image, (i % columns * w, i // columns * h))
    return out


# ---- Pictures ------------------------------------------------------------

def main():
    os.makedirs(OUT, exist_ok=True)
    frame = load(os.path.join(WIDE, 'Internal-Frame-wide.stl'))
    bottom = load(os.path.join(WIDE, 'Bottom-Cover-wide.stl'))
    cover = load(os.path.join(WIDE, 'Top-Cover-Enclosed-wide.stl'))
    legs = joints()
    board = [(box(*BOARD), PCB)]

    # 1. The parts to print, one by one.
    tile = (640, 480)
    names = ['L1', 'L3', 'R1', 'R3', 'L2', 'L4', 'R2', 'R4']
    hips = [load(os.path.join(STL, n + '-v117.stl')) for n in ('L1', 'R1', 'L2', 'R2')]
    shins = [load(os.path.join(STL, n + '-v117.stl')) for n in ('L3', 'R3', 'L4', 'R4')]

    def row(parts, gap):
        """Several parts next to each other along X."""
        out, x = [], 0.0
        for tris in parts:
            t = tris.copy()
            t[:, :, 0] += x - t[:, :, 0].min()
            t[:, :, 2] -= t[:, :, 2].mean()
            out.append(t)
            x = t[:, :, 0].max() + gap
        return np.concatenate(out)

    tiles = [
        caption(render([(cover, SHELL)], -52, 28, tile), 'Top-Cover-Enclosed-wide'),
        caption(render([(cover, SHELL)], 128, -38, tile), 'Top-Cover-Enclosed-wide, from below'),
        caption(render([(frame, FRAME)], -52, 38, tile), 'Internal-Frame-wide'),
        caption(render([(frame, FRAME)], -52, -40, tile), 'Internal-Frame-wide, from below'),
        caption(render([(bottom, FRAME)], -52, 40, tile), 'Bottom-Cover-wide, inside'),
        caption(render([(row(hips, 12), JOINT)], -38, 32, tile), 'Hip joints L1 R1 L2 R2 (original)'),
        caption(render([(row(shins, 14), JOINT)], -38, 32, tile), 'Leg joints L3 R3 L4 R4 (original)'),
        caption(render([(frame, FRAME)] + board, -52, 38, tile), 'Board on the posts of the frame'),
    ]
    sheet(tiles, 2).save(os.path.join(OUT, 'wide-body-parts.png'))

    # 2. The robot put together.
    body = [(bottom, FRAME), (frame, FRAME), (cover, SHELL)]
    robot = body + [(t, JOINT) for t in legs]
    big = (1200, 800)
    views = [
        caption(render(robot, -52, 26, big), 'Front, joints lying flat as in the rest pose', 26),
        caption(render(robot, 128, 26, big), 'Rear: switch opening above, USB opening below', 26),
        caption(render(robot, -90, 89.9, big), 'From above, front at the bottom', 26),
        caption(render([(bottom, FRAME), (frame, FRAME)] + board + [(t, JOINT) for t in legs], -52, 40, big),
                'Top cover off: the board on its posts', 26),
    ]
    sheet(views, 2).save(os.path.join(OUT, 'wide-body-assembled.png'))
    views[0].save(os.path.join(OUT, 'wide-body-front.png'))
    print('wrote wide-body-parts.png, wide-body-assembled.png, wide-body-front.png')


if __name__ == '__main__':
    main()

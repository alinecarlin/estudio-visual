"""Generate the rounded-rectangle optics for the three story card sizes.

The bevel uses the convex squircle and one-interface ray model described at
https://kube.io/blog/liquid-glass-css-svg/.
"""

from base64 import b64encode
from functools import lru_cache
from itertools import chain
from math import asin, atan, exp, hypot, sin, tan, tanh
from struct import pack
from zlib import compress, crc32

GLASS_INDEX = 1.5
BEVEL = 46
MARCADOR_VIDRO = "<!-- glass-optics -->"
SAMPLES_PER_PIXEL = 4
CENTER_BLUR = 3.4
RIM_BLUR = 1.05


def smoothstep(start, end, value):
    progress = min(1, max(0, (value - start) / (end - start)))
    return progress * progress * (3 - 2 * progress)


def rim_geometry(x, y, width, height, corner):
    dx = abs(x - width / 2) - (width / 2 - corner)
    dy = abs(y - height / 2) - (height / 2 - corner)
    corner_x, corner_y = max(dx, 0), max(dy, 0)
    length = hypot(corner_x, corner_y)
    depth = corner - length - min(max(dx, dy), 0)
    sign_x = -1 if x < width / 2 else 1
    sign_y = -1 if y < height / 2 else 1
    if length:
        return depth, sign_x * corner_x / length, sign_y * corner_y / length
    if dx > dy:
        return depth, sign_x, 0
    return depth, 0, sign_y


def ray_profile(thickness):
    """Horizontal travel under a convex squircle cross-section, in CSS pixels."""
    samples = [0.0]
    for index in range(1, BEVEL * SAMPLES_PER_PIXEL + 1):
        outer = 1 - index / (BEVEL * SAMPLES_PER_PIXEL)
        surface = 1 - outer**4
        height = thickness * surface**.25
        slope = (thickness / BEVEL) * outer**3 / surface**.75
        incidence = atan(slope)
        transmitted = asin(sin(incidence) / GLASS_INDEX)
        samples.append(height * tan(incidence - transmitted))
    return samples


def png_data(width, height, pixels, channels):
    def chunk(tag, data):
        return pack(">I", len(data)) + tag + data + pack(">I", crc32(tag + data))

    stride = width * channels
    rows = b"".join(b"\0" + pixels[i:i + stride] for i in range(0, len(pixels), stride))
    header = pack(">IIBBBBB", width, height, 8, 2 if channels == 3 else 0, 0, 0, 0)
    image = (
        b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
        + chunk(b"IDAT", compress(rows, 9)) + chunk(b"IEND", b"")
    )
    return b64encode(image).decode("ascii")


@lru_cache(maxsize=32)
def glass_maps(width, height, corner, thickness):
    profile = ray_profile(thickness)
    # Begin past the very narrow peak of the squircle profile. This keeps
    # highlights crossing the bevel from doubling back near the outer edge.
    peak = max(range(len(profile)), key=profile.__getitem__)
    scale = 2 * profile[peak]
    displacement = bytearray(bytes((128, 128, 0)) * width * height)
    reflection = bytearray(width * height)

    for row in range(height):
        y = row + .5
        if BEVEL + corner <= y < height - BEVEL - corner and width > 2 * BEVEL:
            cols = chain(range(BEVEL), range(width - BEVEL, width))
        else:
            cols = range(width)
        for col in cols:
            edge, nx, ny = rim_geometry(col + .5, y, width, height, corner)
            if not 0 < edge < BEVEL:
                continue

            sample = peak + (len(profile) - 1 - peak) * (edge / BEVEL)
            index = int(sample)
            travel = profile[index] + (sample - index) * (profile[index + 1] - profile[index])
            pixel = row * width + col
            rim = smoothstep(0, 1.8, edge) * (1 - smoothstep(5, 42, edge))
            displacement[pixel * 3:pixel * 3 + 3] = bytes((
                round(255 * (.5 - nx * travel / scale)),
                round(255 * (.5 - ny * travel / scale)),
                round(255 * rim),
            ))

            facing = -.8 * nx - .6 * ny
            highlight = max(0, facing)**4 + .36 * max(0, -facing)**4
            reflection[pixel] = round(56 * highlight * exp(-((edge - 1.9) / 1.65)**2))

    return (
        scale,
        png_data(width, height, bytes(displacement), 3),
        png_data(width, height, bytes(reflection), 1),
    )


def make_filter(name, width, height, corner, thickness):
    scale, vector_map, specular_map = glass_maps(width, height, corner, thickness)
    # Smooth the sampled raster only. The vector map and the rim mask stay intact.
    return f'''<filter id="{name}" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
  <feGaussianBlur in="SourceGraphic" stdDeviation="{CENTER_BLUR}" edgeMode="duplicate" result="soft-backdrop"/>
  <feGaussianBlur in="SourceGraphic" stdDeviation="{RIM_BLUR}" edgeMode="duplicate" result="rim-backdrop"/>
  <feImage href="data:image/png;base64,{vector_map}" width="{width}" height="{height}" preserveAspectRatio="none" result="edge-map"/>
  <feDisplacementMap in="rim-backdrop" in2="edge-map" scale="{scale:.4f}" xChannelSelector="R" yChannelSelector="G" result="warped-backdrop"/>
  <feColorMatrix in="edge-map" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 1 0 0" result="rim-mask"/>
  <feGaussianBlur in="warped-backdrop" stdDeviation="1.3 0.45" edgeMode="duplicate" result="antialiased-rim"/>
  <feComposite in="antialiased-rim" in2="rim-mask" operator="in" result="warped-rim"/>
  <feImage href="data:image/png;base64,{specular_map}" width="{width}" height="{height}" preserveAspectRatio="none" result="specular-map"/>
  <feColorMatrix in="specular-map" type="matrix" values="0 0 0 0 0.93  0 0 0 0 0.97  0 0 0 0 1  1 0 0 0 0" result="specular"/>
  <feMerge result="refracted-glass"><feMergeNode in="soft-backdrop"/><feMergeNode in="warped-rim"/></feMerge>
  <feBlend in="specular" in2="refracted-glass" mode="screen"/>
</filter>'''


def svg_dos_filtros(cards):
    filters = "\n".join(make_filter(*card) for card in cards)
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="0" height="0" class="glass-optics" aria-hidden="true">\n'
        f'<defs>\n{filters}\n</defs>\n</svg>\n'
    )


def finalizar_vidro(pagina, html):
    if MARCADOR_VIDRO not in html:
        return html
    cards = pagina.locator(".glass-card").evaluate_all("""cards => cards.map(card => {
        const rect = card.getBoundingClientRect();
        return [card.dataset.optics, Math.round(rect.width), Math.round(rect.height),
            parseFloat(getComputedStyle(card).borderTopLeftRadius),
            Number(card.dataset.glassThickness || 70)];
    })""")
    filtros = svg_dos_filtros(cards)
    return html.replace(MARCADOR_VIDRO, filtros)

# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy>=2.0", "pillow>=11", "numba>=0.61"]
# ///
"""Ray trace the Accretion hero art: a Schwarzschild black hole and its disk.

Every pixel fires several light rays backwards from the camera. Each ray is a
null geodesic, integrated with RK4 in units where the event horizon is at r = 1:

    d2x/dt2 = -1.5 * h^2 * x / r^5        (h = |x cross v|, conserved)

Rays that cross the plane y = 0 pick up light from a thin, partly transparent
accretion disk. The summed brightness is bloomed, tone mapped, and only then
coloured through a gradient built from the theme palette.

Usage:
    uv run scripts/render_blackhole.py                    # both images
    uv run scripts/render_blackhole.py --only hero-base
    uv run scripts/render_blackhole.py --scale 0.25 --samples 2 --out /tmp/preview
"""

from __future__ import annotations

import argparse
import math
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from numba import njit, prange
from PIL import Image

# --- Palette -----------------------------------------------------------------
# (position on the 0..1 brightness scale, theme colour)
GRADIENT = [
    (0.00, "#0A0A0B"),  # background
    (0.16, "#38211F"),  # faint outer dust
    (0.36, "#9A4E47"),  # dim coral
    (0.52, "#EF796E"),  # coral
    (0.76, "#F6BF72"),  # peach
    (1.00, "#F3EEE7"),  # warm white
]

# --- Camera ------------------------------------------------------------------
CAMERA_DISTANCE = 34.0
CAMERA_ELEVATION = 9.5  # degrees above the disk plane
CAMERA_ROLL = -7.0  # degrees

# --- Disk --------------------------------------------------------------------
DISK_INNER = 2.7
DISK_SPIN = 1.0  # +1 or -1: which side moves towards the camera
DOPPLER_POWER = 1.8  # physical value is 3-4; softened to keep both sides visible
DISK_GAIN = 2.0
DISK_FALLOFF = 1.6  # brightness ~ r^-falloff
STREAK_CONTRAST = 1.45
# Disk images drawn per ray. The third and later ones are thinner than a pixel
# and would only show up as broken hairlines inside the shadow.
MAX_IMAGES = 2

# --- Finishing ---------------------------------------------------------------
EXPOSURE = 1.15
SAMPLE_CLAMP = 6.0  # soft limit per ray, keeps the photon ring free of sparkle
# (blur sigma as a fraction of image height, strength)
BLOOM = [(0.003, 0.10), (0.012, 0.07), (0.045, 0.05), (0.13, 0.030)]
SEED = 7


@dataclass(frozen=True)
class Scene:
    width: int
    height: int
    centre: tuple[float, float]  # hole position as a fraction of the image
    unit: float  # pixels per horizon radius, at the distance of the hole
    disk_outer: float
    stars: int


SCENES = {
    "wallpaper": Scene(3840, 2160, (0.5, 0.5), 122.0, 14.0, 260),
    "hero-base": Scene(2400, 1000, (0.71, 0.5), 60.0, 11.5, 90),
}


# --- Disk texture --------------------------------------------------------------
@njit
def lattice(i: int, j: int, seed: int) -> float:
    """Hash an integer lattice point to a value in 0..1."""
    n = (i * 374761393 + j * 668265263 + seed * 1274126177) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFFFF) / 16777215.0


@njit
def ring_noise(u: float, turn: float, cells: int, seed: int) -> float:
    """Smooth noise in -1..1. The angle (in turns) wraps, so there is no seam."""
    a = (turn - math.floor(turn)) * cells
    i, j = math.floor(u), math.floor(a)
    fu, fa = u - i, a - j
    fu = fu * fu * fu * (fu * (fu * 6 - 15) + 10)
    fa = fa * fa * fa * (fa * (fa * 6 - 15) + 10)
    j0, j1 = int(j) % cells, (int(j) + 1) % cells
    i = int(i)
    low = lattice(i, j0, seed) * (1 - fa) + lattice(i, j1, seed) * fa
    high = lattice(i + 1, j0, seed) * (1 - fa) + lattice(i + 1, j1, seed) * fa
    return 2 * (low * (1 - fu) + high * fu) - 1


@njit
def streaks(r: float, turn: float, footprint: float) -> float:
    """Concentric streaks, from broad bands to hairlines, around 0.

    footprint is the pixel size measured in ln(r). Octaves finer than a pixel
    fade out, which is what prevents moire where the disk is foreshortened.
    """
    u = math.log(r)
    total = 0.0
    freq, amp, cells = 5.0, 0.30, 2
    for octave in range(7):
        keep = 1.0 - (footprint * freq - 0.25) / 0.5
        if keep <= 0:
            break
        keep = min(1.0, keep)
        # Each octave trails by a different amount, like sheared gas.
        swirl = turn + (0.35 + 0.13 * octave) * u + 0.37 * octave
        total += amp * keep * ring_noise(u * freq + 17.3 * octave, swirl, cells, octave + 1)
        freq *= 1.93
        amp *= 0.97
        cells += 1 + octave // 2
    return total


@njit
def smoothstep(a: float, b: float, x: float) -> float:
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


# --- Geodesics -------------------------------------------------------------------
@njit(fastmath=True)
def trace(px, py, pz, vx, vy, vz, outer, pixel, inner, spin, doppler, gain, falloff, contrast):
    """Follow one ray. Returns (light gathered, fraction of the sky still visible)."""
    hx, hy, hz = py * vz - pz * vy, pz * vx - px * vz, px * vy - py * vx
    k = -1.5 * (hx * hx + hy * hy + hz * hz)
    light, clear, travelled, crossings = 0.0, 1.0, 0.0, 0

    for _ in range(1500):
        r2 = px * px + py * py + pz * pz
        r = math.sqrt(r2)
        if r < 1.02:
            return light, 0.0
        if r > outer * 1.15 and px * vx + py * vy + pz * vz > 0:
            break
        dt = 0.045 * r

        # One RK4 step.
        a = k / (r2 * r2 * r)
        ax1, ay1, az1 = a * px, a * py, a * pz
        h = 0.5 * dt
        qx, qy, qz = px + h * vx, py + h * vy, pz + h * vz
        ux2, uy2, uz2 = vx + h * ax1, vy + h * ay1, vz + h * az1
        s = qx * qx + qy * qy + qz * qz
        a = k / (s * s * math.sqrt(s))
        ax2, ay2, az2 = a * qx, a * qy, a * qz
        qx, qy, qz = px + h * ux2, py + h * uy2, pz + h * uz2
        ux3, uy3, uz3 = vx + h * ax2, vy + h * ay2, vz + h * az2
        s = qx * qx + qy * qy + qz * qz
        a = k / (s * s * math.sqrt(s))
        ax3, ay3, az3 = a * qx, a * qy, a * qz
        qx, qy, qz = px + dt * ux3, py + dt * uy3, pz + dt * uz3
        ux4, uy4, uz4 = vx + dt * ax3, vy + dt * ay3, vz + dt * az3
        s = qx * qx + qy * qy + qz * qz
        a = k / (s * s * math.sqrt(s))
        ax4, ay4, az4 = a * qx, a * qy, a * qz
        w = dt / 6
        nx = px + w * (vx + 2 * ux2 + 2 * ux3 + ux4)
        ny = py + w * (vy + 2 * uy2 + 2 * uy3 + uy4)
        nz = pz + w * (vz + 2 * uz2 + 2 * uz3 + uz4)
        mx = vx + w * (ax1 + 2 * ax2 + 2 * ax3 + ax4)
        my = vy + w * (ay1 + 2 * ay2 + 2 * ay3 + ay4)
        mz = vz + w * (az1 + 2 * az2 + 2 * az3 + az4)

        if (py > 0) != (ny > 0):
            # Find the crossing on the cubic Hermite curve through both ends.
            # A straight chord would leave visible facets in the disk.
            t = py / (py - ny)
            for _ in range(3):
                t2, t3 = t * t, t * t * t
                y = ((2 * t3 - 3 * t2 + 1) * py + (t3 - 2 * t2 + t) * dt * vy
                     + (3 * t2 - 2 * t3) * ny + (t3 - t2) * dt * my)
                dy = ((6 * t2 - 6 * t) * (py - ny) + (3 * t2 - 4 * t + 1) * dt * vy
                      + (3 * t2 - 2 * t) * dt * my)
                if abs(dy) > 1e-9:
                    t = min(1.0, max(0.0, t - y / dy))
            t2, t3 = t * t, t * t * t
            c0, c1 = 2 * t3 - 3 * t2 + 1, (t3 - 2 * t2 + t) * dt
            c2, c3 = 3 * t2 - 2 * t3, (t3 - t2) * dt
            x = c0 * px + c1 * vx + c2 * nx + c3 * mx
            z = c0 * pz + c1 * vz + c2 * nz + c3 * mz
            rho = math.sqrt(x * x + z * z)

            if inner < rho < outer and crossings < MAX_IMAGES:
                dx, dy, dz = vx + t * (mx - vx), vy + t * (my - vy), vz + t * (mz - vz)
                speed = math.sqrt(dx * dx + dy * dy + dz * dz)
                slant = max(0.03, abs(dy) / speed)
                # Higher-order images are squeezed hard, so widen their footprint.
                spread = pixel * (travelled + t * dt * speed) / (slant * rho) * 6.0**crossings
                turn = math.atan2(z, x) / (2 * math.pi)
                tex = math.exp(contrast * streaks(rho, turn, spread))

                # Relativistic beaming for gas on circular orbits.
                beta = spin * math.sqrt(0.5 / (rho - 1.0))
                along = (-z * dx + x * dz) / (rho * speed)
                shift = math.sqrt(1 - beta * beta) / (1 + beta * along)

                edge = smoothstep(inner, inner * 1.22, rho)
                fade = 1 - smoothstep(outer * 0.38, outer, rho)
                glow = gain * (inner / rho)**falloff * edge * fade * tex * shift**doppler
                depth = 3.2 * edge * fade * (0.55 + 0.45 * tex)
                cover = 1 - math.exp(-depth * min(4.0, 0.35 / slant))
                light += clear * cover * glow
                clear *= 1 - cover
                if clear < 0.004:
                    return light, 0.0
            crossings += 1

        travelled += dt * math.sqrt(vx * vx + vy * vy + vz * vz)
        px, py, pz, vx, vy, vz = nx, ny, nz, mx, my, mz
    else:
        clear = 0.0  # still orbiting: treat as captured
    return light, clear


@njit(parallel=True)
def render(width, height, cx, cy, focal, eye, right, up, forward, outer, n, clamp, disk):
    """Average n x n rays per pixel. Returns brightness and sky visibility."""
    light = np.zeros((height, width), np.float32)
    sky = np.zeros((height, width), np.float32)
    inner, spin, doppler, gain, falloff, contrast = disk
    for j in prange(height):
        for i in range(width):
            total, seen = 0.0, 0.0
            for s in range(n * n):
                # A sheared grid gives n*n distinct offsets on both axes.
                sx = (s % n + (s // n + 0.5) / n) / n
                sy = (s // n + (s % n + 0.5) / n) / n
                u = (i + sx - cx) / focal
                v = (cy - j - sy) / focal
                d = forward + u * right + v * up
                d /= math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2)
                got, clear = trace(eye[0], eye[1], eye[2], d[0], d[1], d[2], outer, 1 / focal,
                                   inner, spin, doppler, gain, falloff, contrast)
                total += got / (1 + got / clamp)
                seen += clear
            light[j, i] = total / (n * n)
            sky[j, i] = seen / (n * n)
    return light, sky


# --- Finishing ---------------------------------------------------------------------
def add_stars(light, sky, count, scale, rng):
    """Sprinkle faint, soft stars wherever the sky is visible."""
    height, width = light.shape
    for _ in range(count):
        x, y = rng.uniform(0, width), rng.uniform(0, height)
        power = 0.05 + 0.35 * rng.random() ** 4
        sigma = max(0.45, rng.uniform(0.7, 1.15) * scale)
        reach = math.ceil(4 * sigma)
        x0, x1 = max(0, int(x) - reach), min(width, int(x) + reach + 1)
        y0, y1 = max(0, int(y) - reach), min(height, int(y) + reach + 1)
        yy, xx = np.mgrid[y0:y1, x0:x1]
        dot = np.exp(-((xx + 0.5 - x) ** 2 + (yy + 0.5 - y) ** 2) / (2 * sigma**2))
        light[y0:y1, x0:x1] += (power * dot * sky[y0:y1, x0:x1] ** 2).astype(np.float32)


def bloom(light):
    """Add wide Gaussian glows in one FFT pass, padded so nothing wraps round."""
    height, width = light.shape
    pad = int(height * 0.4)
    shape = (height + pad, width + pad)
    fy = np.fft.fftfreq(shape[0])[:, None]
    fx = np.fft.rfftfreq(shape[1])[None, :]
    f2 = fy**2 + fx**2
    transfer = np.ones_like(f2)
    for sigma, strength in BLOOM:
        transfer += strength * np.exp(-2 * (math.pi * sigma * height) ** 2 * f2)
    out = np.fft.irfft2(np.fft.rfft2(light, shape) * transfer, shape)
    return np.maximum(out[:height, :width], 0)


def gradient_table(size=4096):
    """Interpolate the palette in Oklab and round off the corners at each stop."""
    m1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929],
                   [0.2119034982, 0.6806995451, 0.1073969566],
                   [0.0883024619, 0.2817188376, 0.6299787005]])
    m2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468],
                   [1.9779984951, -2.4285922050, 0.4505937099],
                   [0.0259040371, 0.7827717662, -0.8086757660]])
    srgb = np.array([[int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)] for _, c in GRADIENT])
    linear = np.where(srgb <= 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4)
    lab = np.cbrt(linear @ m1.T) @ m2.T
    t = np.linspace(0, 1, size)
    table = np.stack([np.interp(t, [p for p, _ in GRADIENT], lab[:, c]) for c in range(3)], 1)
    # Odd reflection at both ends keeps the first and last colours exact.
    pad = size // 8
    padded = np.concatenate([2 * table[0] - table[pad:0:-1], table,
                             2 * table[-1] - table[-2:-pad - 2:-1]])
    kernel = np.exp(-0.5 * (np.arange(-pad, pad + 1) / (size * 0.03)) ** 2)
    kernel /= kernel.sum()
    table = np.stack([np.convolve(padded[:, c], kernel, "valid") for c in range(3)], 1)
    linear = np.clip((table @ np.linalg.inv(m2).T) ** 3 @ np.linalg.inv(m1).T, 0, 1)
    srgb = np.where(linear <= 0.0031308, linear * 12.92, 1.055 * linear ** (1 / 2.4) - 0.055)
    return srgb * 255


def colourise(light, rng):
    """Tone map, apply the palette, and dither down to 8 bits."""
    tone = 1 - np.exp(-EXPOSURE * light)
    table = gradient_table()
    grid = np.linspace(0, 1, len(table))
    noise = rng.random(light.shape)
    # Rounding first keeps flat background pixels exactly on #0A0A0B.
    channels = [np.floor(np.round(np.interp(tone, grid, table[:, c]), 2) + noise) for c in range(3)]
    return np.clip(np.stack(channels, -1), 0, 255).astype(np.uint8)


def camera():
    """Eye position and the right / up / forward axes, rolled."""
    e, roll = math.radians(CAMERA_ELEVATION), math.radians(CAMERA_ROLL)
    eye = CAMERA_DISTANCE * np.array([0.0, math.sin(e), -math.cos(e)])
    forward = -eye / CAMERA_DISTANCE
    right = np.array([1.0, 0.0, 0.0])
    up = np.cross(forward, right)
    return (eye, right * math.cos(roll) + up * math.sin(roll),
            up * math.cos(roll) - right * math.sin(roll), forward)


def draw(name, scale, samples, folder):
    scene, start = SCENES[name], time.perf_counter()
    width, height = round(scene.width * scale), round(scene.height * scale)
    eye, right, up, forward = camera()
    disk = (DISK_INNER, DISK_SPIN, DOPPLER_POWER, DISK_GAIN, DISK_FALLOFF, STREAK_CONTRAST)
    light, sky = render(width, height, scene.centre[0] * width, scene.centre[1] * height,
                        scene.unit * scale * CAMERA_DISTANCE, eye, right, up, forward,
                        scene.disk_outer, samples, SAMPLE_CLAMP, disk)
    rng = np.random.default_rng(SEED)
    add_stars(light, sky, scene.stars, scale * scene.height / 1400, rng)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{name}.png"
    Image.fromarray(colourise(bloom(light), rng)).save(path, optimize=True)
    print(f"{path}  {width}x{height}  {path.stat().st_size / 1e6:.1f} MB  "
          f"{time.perf_counter() - start:.0f} s")


def main():
    parser = argparse.ArgumentParser(description="Render the Accretion black hole art.")
    parser.add_argument("--only", choices=SCENES, help="render a single image")
    parser.add_argument("--samples", type=int, default=4, help="rays per pixel side (default 4)")
    parser.add_argument("--scale", type=float, default=1.0, help="size multiplier for previews")
    parser.add_argument("--out", type=Path, help="output folder (default: assets/)",
                        default=Path(__file__).resolve().parent.parent / "assets")
    args = parser.parse_args()
    if args.samples < 1 or args.scale <= 0:
        parser.error("--samples and --scale must be positive")
    for name in [args.only] if args.only else SCENES:
        draw(name, args.scale, args.samples, args.out)


if __name__ == "__main__":
    main()

"""Deterministic tree mesh export with sRGB vertex colours."""
import argparse
import math
from pathlib import Path

import numpy as np

from botany import crown_arrays


def srgb8(rgb):
    linear = np.clip(rgb, 0.0, 1.0)
    encoded = np.where(linear <= 0.0031308, linear * 12.92,
                       1.055 * linear ** (1.0 / 2.4) - 0.055)
    return np.rint(255 * encoded).astype(np.uint8)


def export(path, species, lod, seed, height):
    if not math.isfinite(height) or height <= 0:
        raise ValueError("height must be positive and finite")
    xyz, faces, rgb = crown_arrays(species, lod, seed)
    points = np.column_stack((xyz.astype(np.float64) * height, srgb8(rgb)))
    if points[:, 2].max() > np.finfo(np.float32).max or points[:, 2].max() < np.finfo(np.float32).tiny:
        raise ValueError("height outside PLY float range")

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="ascii", newline="\n") as out:
        out.write(f"""ply
format ascii 1.0
comment tree-crown-lod {species} lod {lod} seed {seed}
comment metres Z-up sRGB
element vertex {len(xyz)}
property float x
property float y
property float z
property uchar red
property uchar green
property uchar blue
element face {len(faces)}
property list uchar int vertex_indices
end_header
""")
        np.savetxt(out, points, fmt="%.9g %.9g %.9g %d %d %d")
        np.savetxt(out, faces, fmt="3 %d %d %d")
    return len(xyz), len(faces)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new .ply file")
    parser.add_argument("--species", choices=("pine", "broadleaf"), default="pine")
    parser.add_argument("--lod", choices=range(-1, 4), type=int, default=1,
                        help="-1 is most detailed, 3 is coarsest")
    parser.add_argument("--height", type=float, default=8.0, help="above-ground metres")
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()
    if args.output.suffix.lower() != ".ply":
        parser.error("output must end in .ply")
    try:
        vertices, faces = export(args.output, args.species, args.lod, args.seed, args.height)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"{args.output}: {vertices} vertices, {faces} triangles")


if __name__ == "__main__":
    main()

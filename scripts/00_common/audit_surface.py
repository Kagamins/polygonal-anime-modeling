"""Read-only triangle and UV diagnostics for the skill's uncompressed Blender GLBs."""
import argparse
import json

import numpy as np

from glbio import Glb


def values(g, i, kind):
    a = g.j["accessors"][i]
    types = (5121, 5123, 5125) if kind == "SCALAR" else (5126,)
    if (a["type"] != kind or a["componentType"] not in types or "sparse" in a
            or "bufferView" not in a or a.get("normalized")):
        raise ValueError(f"Expected dense {kind} accessor at {i}")
    view = g.j["bufferViews"][a["bufferView"]]
    if view["buffer"] != 0 or "byteStride" in view or "extensions" in view:
        raise ValueError(f"Expected packed, embedded, uncompressed data at accessor {i}")
    data = g.acc(i)
    if not len(data) or not np.isfinite(data).all():
        raise ValueError(f"Empty or nonfinite accessor {i}")
    return data


def summary(mask):
    return {"count": int(mask.sum()), "first_ids": np.flatnonzero(mask)[:5].tolist()}


def percentile(values, weights, fraction):
    order = np.argsort(values)
    cumulative = np.cumsum(weights[order])
    i = np.searchsorted(cumulative, fraction * cumulative[-1])
    return float(values[order[i]])


def surface(xyz, uv, indices, size):
    """Measure raw mesh-local positions and UV0. Triangle numbers are primitive-local."""
    points = xyz[indices].astype(float)
    ab = points[:, 1] - points[:, 0]
    ac = points[:, 2] - points[:, 0]
    area2 = np.linalg.norm(np.cross(ab, ac), axis=1)
    valid = area2 > 0
    report = {"triangles": len(indices), "zero_area_3d": summary(~valid)}
    # Dimensionless quality is 1 for equilateral triangles, approaching 0 for slivers.
    lengths2 = (ab**2 + ac**2 + (ab-ac)**2).sum(axis=1)
    if valid.any():
        ids = np.flatnonzero(valid)
        quality = 2 * np.sqrt(3) * area2[ids] / lengths2[ids]
        worst = int(ids[quality.argmin()])
        report["thinnest"] = dict(id=worst, quality=float(quality.min()),
                                   vertices=indices[worst].tolist())
    if uv is None:
        return dict(report, uv0="missing")
    tex = uv[indices].astype(float)
    outside = ((tex < -1e-6) | (tex > 1 + 1e-6)).any(axis=(1, 2))
    du = (tex[:, 1] - tex[:, 0]) * size
    dv = (tex[:, 2] - tex[:, 0]) * size
    det = du[:, 0] * dv[:, 1] - du[:, 1] * dv[:, 0]
    report.update(outside_uv0=summary(outside), zero_area_uv=summary(det == 0))
    ids = np.flatnonzero(valid & (det != 0))
    if not len(ids):
        return dict(report, uv0="no measurable triangles")

    # In the triangle plane choose x along AB. The pixel Jacobian's singular
    # values measure maximal and minimal pixels per unit, independent of rotation.
    width = np.linalg.norm(ab[ids], axis=1)
    offset = (ab[ids] * ac[ids]).sum(axis=1) / width
    height = area2[ids] / width
    x = du[ids] / width[:, None]
    y = (dv[ids] - x * offset[:, None]) / height[:, None]
    major = np.linalg.svd(np.stack((x, y), axis=2), compute_uv=False)[:, 0]
    density2 = np.abs(det[ids]) / area2[ids]
    ratio = major**2 / density2
    worst = int(ids[ratio.argmax()])
    report["uv0"] = dict(
        measurable=len(ids),
        median_px_per_local_unit=percentile(np.sqrt(density2), area2[ids], .5),
        p95_stretch=percentile(ratio, area2[ids], .95),
        worst=dict(id=worst, stretch=float(ratio.max()), vertices=indices[worst].tolist(),
                   uv_center=tex[worst].mean(axis=0).tolist()))
    return report


def audit(path, size, match=""):
    g = Glb(path)
    if len(g.j["buffers"]) != 1 or "uri" in g.j["buffers"][0]:
        raise ValueError("Expected one embedded buffer")
    rows = []
    for mi, mesh in enumerate(g.j["meshes"]):
        name = mesh.get("name", str(mi))
        if match.casefold() not in name.casefold():
            continue
        for pi, p in enumerate(mesh["primitives"]):
            if p.get("mode", 4) != 4 or "KHR_draco_mesh_compression" in p.get("extensions", {}):
                raise ValueError(f"{name}: expected uncompressed triangles")
            a = p["attributes"]
            xyz = values(g, a["POSITION"], "VEC3")
            uv = values(g, a["TEXCOORD_0"], "VEC2") if "TEXCOORD_0" in a else None
            if uv is not None and len(xyz) != len(uv):
                raise ValueError(f"{name}: UV count differs from position count")
            idx = values(g, p["indices"], "SCALAR") if "indices" in p else np.arange(len(xyz))
            if idx.size % 3 or idx.max() >= len(xyz):
                raise ValueError(f"{name}: invalid triangle indices")
            row = surface(xyz, uv, idx.reshape(-1, 3), size)
            rows.append(dict(mesh=mi, name=name, primitive=pi, material=p.get("material"), **row))
    if not rows:
        raise ValueError("No matching mesh primitives")
    return dict(source=str(path), assumed_pixels=size, triangles=sum(r["triangles"] for r in rows),
                primitives=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("glb")
    parser.add_argument("--size", type=int, nargs=2, required=True, metavar=("WIDTH", "HEIGHT"))
    parser.add_argument("--mesh", default="", help="Case-insensitive mesh name substring")
    args = parser.parse_args()
    if min(args.size) <= 0:
        parser.error("Texture dimensions must be positive")
    print(json.dumps(audit(args.glb, args.size, args.mesh), indent=2, allow_nan=False))

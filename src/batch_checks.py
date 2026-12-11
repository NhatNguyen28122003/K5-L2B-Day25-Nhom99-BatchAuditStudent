"""Run box rules and lot rules over a group's six lots, then write batch_report.json.

    python src/batch_checks.py data --out ket-qua/batch_report.json --flags ket-qua/flags.csv
    python src/batch_checks.py data --fixed ket-qua --out ket-qua/batch_report_sau_sua.json

`data` holds lo1 … lo6 from the coach's zip, each with prelabel.json and lidar/<frame>.bin.
With --fixed DIR, a lot whose DIR/lo<n>_fixed.json exists is read from that file instead.

Two kinds of rules, found by name:
  rule_*(box, ctx)        -> list of E codes for one box
  batch_rule_*(lot, ctx)  -> {"flag": bool, "type": "L-…", "evidence": {...}} for a whole lot
`lot` is the list of every box in the lot (all frames). `ctx` gives ctx.points_in(box),
ctx.ground_z(box) and ctx.neighbors(box, r), each read from the frame the box belongs to.
The starter ships three box rules from Day 24 and ONE lot rule (median box base per class).
The other lot rules, and the thresholds, are the group's work: write them from audit_plan.md.
"""

import argparse
import csv
import json
import math
from pathlib import Path
import re
import statistics
import sys

import numpy as np

# Table 4.3: (min, max) of length, width, height in metres
SIZES = {
    "Car": ((3.8, 5.3), (1.7, 2.1), (1.4, 2.1)),
    "Truck": ((2.0, 16.0), (1.5, 2.6), (0.8, 4.1)),
    "Bus": ((10.0, 18.5), (2.5, 3.1), (3.0, 3.5)),
    "Cyclist": ((1.6, 3.5), (0.5, 1.5), (1.4, 2.0)),
    "Pedestrian": ((0.3, 0.9), (0.3, 0.9), (0.9, 1.95)),
}
# Median box base (z - h/2) per class over the VF reference labels, in metres
REF_BASE = {"Car": -1.74, "Truck": -1.65, "Bus": -1.73, "Cyclist": -1.56, "Pedestrian": -1.46}
LOT_TYPES = ("L-YAW", "L-SIZE", "L-Z", "L-XY", "L-OTHER", "L-NONE")
MAX_RANGE = 50.0


class LotContext:
    """Point clouds and boxes of one lot. Every method takes a box and uses that box's frame."""

    def __init__(self, lot_dir, boxes):
        self.lot_dir = Path(lot_dir)
        self.by_frame = {}
        for box in boxes:
            self.by_frame.setdefault(box["frame"], []).append(box)
        self._points = {}

    def points(self, frame):
        if frame not in self._points:
            path = self.lot_dir / "lidar" / f"{frame}.bin"
            if not path.is_file() or not path.stat().st_size or path.stat().st_size % 16:
                raise ValueError(f"{path}: thiếu hoặc sai kích thước BIN (float32 x 4)")
            self._points[frame] = np.fromfile(path, dtype="<f4").reshape(-1, 4)
        return self._points[frame]

    def footprint(self, box):
        pts = self.points(box["frame"])
        dx, dy = pts[:, 0] - box["x"], pts[:, 1] - box["y"]
        c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
        return pts, abs(c * dx + s * dy), abs(-s * dx + c * dy)

    def points_in(self, box):
        pts, u, v = self.footprint(box)
        return pts[(u <= box["l"] / 2) & (v <= box["w"] / 2) & (abs(pts[:, 2] - box["z"]) <= box["h"] / 2)]

    def ground_z(self, box):
        """5th percentile of the ring 0–4 m around the footprint, or None when the ring is too sparse."""
        pts, u, v = self.footprint(box)
        l, w = box["l"] / 2, box["w"] / 2
        z = pts[(u <= l + 4) & (v <= w + 4) & ((u > l) | (v > w)), 2]
        if len(z) < 12:
            return None
        ground = float(np.percentile(z, 5))
        if np.count_nonzero((z >= ground - 0.1) & (z <= ground + 0.15)) < 12:
            return None
        return ground

    def neighbors(self, box, radius):
        return [o for o in self.by_frame.get(box["frame"], ()) if o is not box
                and math.hypot(o["x"] - box["x"], o["y"] - box["y"]) <= radius]


def base(box):
    return box["z"] - box["h"] / 2


# ---- Box rules (Day 24). Each returns a list of E codes. ----

def rule_base(box, ctx):
    ground = ctx.ground_z(box)
    return ["E2"] if ground is not None and abs(base(box) - ground) > 0.3 else []


def rule_size(box, ctx):
    bounds = [(low * 0.85, high * 1.15) for low, high in SIZES[box["label"]]]
    return ["E3"] if any(not low <= box[k] <= high for k, (low, high) in zip("lwh", bounds)) else []


def rule_points(box, ctx):
    # Few points are a reason to look for E6, but a real object far away or occluded also has few.
    return ["E6"] if len(ctx.points_in(box)) < 5 else []


def _ang_diff(a, b):
    return abs((a - b + math.pi) % math.tau - math.pi)


# ---- Lot rules. Each returns {"flag", "type", "evidence"}. ----

def batch_rule_base(lot, ctx):
    """Detect lot-wide vertical offset (L-Z) using both REF_BASE and local ground_z."""
    evidence, flag = {}, False
    for cls, ref in REF_BASE.items():
        grp = [b for b in lot if b["label"] == cls]
        if len(grp) < 10:
            continue
        values = [base(b) for b in grp]
        median_base = round(statistics.median(values), 3)
        dz_ground = [base(b) - g for b in grp if (g := ctx.ground_z(b)) is not None]
        if len(dz_ground) < 8:
            continue
        med_dz = round(statistics.median(dz_ground), 3)
        e2_rate = round(sum(abs(d) > 0.3 for d in dz_ground) / len(dz_ground), 3)
        key = cls.lower()
        evidence[f"median_base_{key}"] = median_base
        evidence[f"median_base_minus_ground_{key}"] = med_dz
        evidence[f"e2_rate_{key}"] = e2_rate
        evidence[f"n_{key}"] = len(grp)
        if abs(median_base - ref) > 0.35 and abs(med_dz) > 0.35:
            flag = True
            evidence[f"ref_{key}"] = ref
    return {"flag": flag, "type": "L-Z" if flag else "L-NONE", "evidence": evidence}


def batch_rule_size(lot, ctx):
    """Detect lot-wide box scaling error (L-SIZE) against Table 4.3 bounds."""
    evidence, flag = {}, False
    for cls, limits in SIZES.items():
        grp = [b for b in lot if b["label"] == cls]
        if len(grp) < 15:
            continue
        meds = {k: round(statistics.median(b[k] for b in grp), 3) for k in "lwh"}
        inside = sum(
            all(low <= b[k] <= high for k, (low, high) in zip("lwh", limits))
            for b in grp
        )
        inside_rate = round(inside / len(grp), 3)
        e3_bounds = [(low * 0.85, high * 1.15) for low, high in limits]
        e3_cnt = sum(
            any(not low <= b[k] <= high for k, (low, high) in zip("lwh", e3_bounds))
            for b in grp
        )
        e3_rate = round(e3_cnt / len(grp), 3)
        out_dims = sum(not (low <= meds[k] <= high) for k, (low, high) in zip("lwh", limits))
        key = cls.lower()
        evidence[f"median_lwh_{key}"] = [meds["l"], meds["w"], meds["h"]]
        evidence[f"inside_4_3_{key}"] = inside_rate
        evidence[f"e3_rate_{key}"] = e3_rate
        evidence[f"n_{key}"] = len(grp)
        if inside_rate < 0.20 and (e3_rate >= 0.25 or out_dims >= 2):
            flag = True
    return {"flag": flag, "type": "L-SIZE" if flag else "L-NONE", "evidence": evidence}


def batch_rule_xy(lot, ctx):
    """Detect lot-wide planar translation (L-XY) via LiDAR point-containment gain and centroid offset."""
    if len(lot) < 15:
        return {"flag": False, "type": "L-NONE", "evidence": {}}
    # Extract above-ground points in an expanded neighborhood around each box
    items = []
    cyc_dx, cyc_dy = [], []
    e6_cnt = 0
    for b in lot:
        pts = ctx.points(b["frame"])
        g = ctx.ground_z(b)
        z_lo = (g + 0.25) if g is not None else -1.4
        pin = ctx.points_in(b)
        if len(pin) < 5:
            e6_cnt += 1
        if b["label"] == "Cyclist" and len(pin) >= 10:
            p_ag = pin[pin[:, 2] > z_lo]
            p_use = p_ag if len(p_ag) >= 10 else pin
            cyc_dx.append(float(np.median(p_use[:, 0]) - b["x"]))
            cyc_dy.append(float(np.median(p_use[:, 1]) - b["y"]))
        dx0 = pts[:, 0] - b["x"]
        dy0 = pts[:, 1] - b["y"]
        r = max(b["l"], b["w"]) * 0.6 + 1.0
        m = (
            (np.abs(dx0) < r) & (np.abs(dy0) < r)
            & (pts[:, 2] > z_lo) & (pts[:, 2] < b["z"] + b["h"] / 2 + 0.4)
        )
        p = pts[m]
        if len(p) >= 5:
            c, s = math.cos(b["yaw"]), math.sin(b["yaw"])
            items.append((p[:, 0] - b["x"], p[:, 1] - b["y"], c, s, b["l"] / 2, b["w"] / 2, len(p)))

    if len(items) < 15:
        return {"flag": False, "type": "L-NONE", "evidence": {}}

    def score_shift(dx, dy):
        total = 0.0
        for px, py, c, s, hl, hw, n in items:
            rx, ry = px - dx, py - dy
            ins = (np.abs(c * rx + s * ry) <= hl) & (np.abs(-s * rx + c * ry) <= hw)
            total += int(np.count_nonzero(ins)) / n
        return total

    base_score = score_shift(0.0, 0.0)
    best = (base_score, 0.0, 0.0)
    for dx in np.linspace(-0.8, 0.8, 9):
        for dy in np.linspace(-0.8, 0.8, 9):
            sc = score_shift(float(dx), float(dy))
            if sc > best[0]:
                best = (sc, float(dx), float(dy))
    # Fine refinement around best coarse shift
    bx0, by0 = best[1], best[2]
    for dx in np.linspace(bx0 - 0.15, bx0 + 0.15, 7):
        for dy in np.linspace(by0 - 0.15, by0 + 0.15, 7):
            sc = score_shift(float(dx), float(dy))
            if sc > best[0]:
                best = (sc, float(dx), float(dy))

    gain = round(best[0] / max(base_score, 1e-6), 3)
    opt_dx, opt_dy = round(best[1], 3), round(best[2], 3)
    opt_dist = round(math.hypot(opt_dx, opt_dy), 3)
    evidence = {
        "n_boxes": len(lot),
        "e6_rate": round(e6_cnt / len(lot), 3),
        "opt_fix_dx": opt_dx,
        "opt_fix_dy": opt_dy,
        "opt_shift_m": opt_dist,
        "point_capture_gain": gain,
    }
    cyc_offset = None
    if len(cyc_dx) >= 15:
        cdx, cdy = round(statistics.median(cyc_dx), 3), round(statistics.median(cyc_dy), 3)
        cyc_offset = round(math.hypot(cdx, cdy), 3)
        evidence["cyclist_pts_offset_dx"] = cdx
        evidence["cyclist_pts_offset_dy"] = cdy
        evidence["cyclist_pts_offset_m"] = cyc_offset

    flag = gain >= 1.20 and opt_dist >= 0.30 and (cyc_offset is None or cyc_offset >= 0.15)
    return {"flag": flag, "type": "L-XY" if flag else "L-NONE", "evidence": evidence}


def batch_rule_yaw(lot, ctx):
    """Detect lot-wide 180-deg heading flip (L-YAW) on Cyclist vs nearby Cars and traffic flow."""
    cycs = [b for b in lot if b["label"] == "Cyclist"]
    if len(cycs) < 15:
        return {"flag": False, "type": "L-NONE", "evidence": {}}

    opp_all = tot_all = 0
    opp_par = tot_par = 0
    for b in cycs:
        cars = [nb for nb in ctx.neighbors(b, 8.0) if nb["label"] == "Car"]
        if not cars:
            continue
        nearest = min(cars, key=lambda o: math.hypot(o["x"] - b["x"], o["y"] - b["y"]))
        tot_all += 1
        if math.degrees(_ang_diff(b["yaw"], nearest["yaw"])) > 135.0:
            opp_all += 1
        par_cars = [
            nb for nb in cars
            if math.degrees(_ang_diff(b["yaw"], nb["yaw"])) < 45.0
            or math.degrees(_ang_diff(b["yaw"], nb["yaw"])) > 135.0
        ]
        if par_cars:
            np_car = min(par_cars, key=lambda o: math.hypot(o["x"] - b["x"], o["y"] - b["y"]))
            tot_par += 1
            if math.degrees(_ang_diff(b["yaw"], np_car["yaw"])) > 135.0:
                opp_par += 1

    # Also compare right-lane (y < -2, expected +X) & left-lane (y > 2, expected -X) heading
    lane_opp = lane_tot = 0
    for b in cycs:
        deg = math.degrees(b["yaw"]) % 360.0
        facing_px = deg < 45.0 or deg >= 315.0
        facing_nx = 135.0 <= deg < 225.0
        if b["y"] < -2.0 and (facing_px or facing_nx):
            lane_tot += 1
            if facing_nx:
                lane_opp += 1
        elif b["y"] > 2.0 and (facing_px or facing_nx):
            lane_tot += 1
            if facing_px:
                lane_opp += 1

    opp_rate_8m = round(opp_all / tot_all, 3) if tot_all else 0.0
    opp_par_rate_8m = round(opp_par / tot_par, 3) if tot_par else 0.0
    lane_opp_rate = round(lane_opp / lane_tot, 3) if lane_tot else 0.0

    evidence = {
        "n_cyclist": len(cycs),
        "n_near_car_8m": tot_all,
        "opp_135_rate_8m": opp_rate_8m,
        "n_par_car_8m": tot_par,
        "opp_par_car_8m_rate": opp_par_rate_8m,
        "lane_opp_count": f"{lane_opp}/{lane_tot}",
        "lane_opp_rate": lane_opp_rate,
    }
    flag = (
        tot_par >= 8
        and opp_par_rate_8m >= 0.60
        and opp_rate_8m >= 0.40
        and (lane_tot < 8 or lane_opp_rate >= 0.65)
    )
    return {"flag": flag, "type": "L-YAW" if flag else "L-NONE", "evidence": evidence}


def read_lot(path):
    """Boxes of one lot file. box_id is p<n>, the box's position in its frame, as prelabel.py push and to-csv use."""
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    boxes = []
    for frame, items in sorted(doc["frames"].items()):
        if re.fullmatch(r"s\d{2}f\d{2}", frame) is None:
            raise ValueError(f"{path}: tên frame không đúng dạng sSSfII: {frame}")
        for n, raw in enumerate(items, 1):
            box = {k: float(raw[src]) for k, src in
                   (("x", "x"), ("y", "y"), ("z", "z"), ("l", "length"), ("w", "width"), ("h", "height"))}
            box["yaw"] = float(raw["yaw"]) % math.tau
            if not all(map(math.isfinite, box.values())) or min(box["l"], box["w"], box["h"]) <= 0:
                raise ValueError(f"{path} frame {frame} hộp {n}: số không hữu hạn hoặc kích thước <= 0")
            if raw["label"] not in SIZES:
                raise ValueError(f"{path} frame {frame} hộp {n}: lớp lạ {raw['label']!r}")
            if math.hypot(box["x"], box["y"]) > MAX_RANGE:
                continue
            boxes.append(dict(box, frame=frame, label=raw["label"], score=raw.get("score"),
                              box_id=f"p{n}"))
    return boxes


def find_lots(data_dir, fixed_dir=None):
    lots = {}
    for lot_dir in sorted(Path(data_dir).glob("lo*"), key=lambda p: (len(p.name), p.name)):
        if re.fullmatch(r"lo\d+", lot_dir.name) and (lot_dir / "prelabel.json").is_file():
            fixed = Path(fixed_dir) / f"{lot_dir.name}_fixed.json" if fixed_dir else None
            lots[lot_dir.name] = (lot_dir, fixed if fixed and fixed.is_file() else lot_dir / "prelabel.json")
    if not lots:
        raise ValueError(f"{data_dir}: không thấy lo<n>/prelabel.json")
    return lots


def class_table(name, boxes):
    rows = []
    for cls in SIZES:
        group = [b for b in boxes if b["label"] == cls]
        if not group:
            continue
        med = {k: statistics.median(b[k] for b in group) for k in "lwh"}
        inside = sum(all(low <= b[k] <= high for k, (low, high) in zip("lwh", SIZES[cls])) for b in group)
        rows.append((name, cls, len(group), *(round(med[k], 2) for k in "lwh"),
                     round(inside / len(group), 2), round(statistics.median(base(b) for b in group), 2)))
    return rows


def run(lots):
    box_rules = [(n, f) for n, f in globals().items() if n.startswith("rule_") and callable(f)]
    lot_rules = [(n, f) for n, f in globals().items() if n.startswith("batch_rule_") and callable(f)]
    report, flags, table = [], [], []
    for name, (lot_dir, path) in lots.items():
        boxes = read_lot(path)
        ctx = LotContext(lot_dir, boxes)
        for box in boxes:
            for rule_name, rule in box_rules:
                flags.extend((name, box["frame"], box["box_id"], box["label"], code, rule_name)
                             for code in rule(box, ctx))
        entries = []
        for rule_name, rule in lot_rules:
            result = rule(boxes, ctx)
            if result.get("type") not in LOT_TYPES or not isinstance(result.get("evidence", {}), dict):
                raise ValueError(f"{rule_name} trả type ngoài {LOT_TYPES} hoặc evidence không phải dict")
            if result.get("flag"):
                entries.append({"lot": name, "flag": True, "type": result["type"],
                                "evidence": result.get("evidence", {}), "rule": rule_name})
        report.extend(entries or [{"lot": name, "flag": False, "type": "L-NONE", "evidence": {}}])
        table.extend(class_table(name, boxes))
    return report, flags, table


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data", type=Path, help="thư mục chứa lo1 … lo6")
    parser.add_argument("--fixed", type=Path, help="thư mục có lo<n>_fixed.json để dùng thay prelabel.json")
    parser.add_argument("--out", type=Path, default=Path("batch_report.json"))
    parser.add_argument("--flags", type=Path, help="ghi cờ từng box ra CSV")
    args = parser.parse_args()
    try:
        report, flags, table = run(find_lots(args.data, args.fixed))
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.flags:
        with args.flags.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(("lot", "frame", "box_id", "class", "code", "rule"))
            writer.writerows(flags)
    print("lot | class | n | l | w | h | trong_bang_4_3 | base")
    for row in table:
        print(" | ".join(map(str, row)))
    flagged = [f"{e['lot']}:{e['type']}" for e in report if e["flag"]]
    print(f"{len(flags)} cờ box, lô có cờ: {', '.join(flagged) or 'không'} -> {args.out}", file=sys.stderr)


if __name__ == "__main__":
    main()

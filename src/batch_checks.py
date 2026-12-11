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


# ---- Lot rules. Each returns {"flag", "type", "evidence"}. ----

def batch_rule_base(lot, ctx):
    """Example: median box base per class against REF_BASE. Threshold 0.25 m is a placeholder."""
    evidence, flag = {}, False
    for cls, ref in REF_BASE.items():
        values = [base(b) for b in lot if b["label"] == cls]
        if len(values) < 5:
            continue
        median = round(statistics.median(values), 3)
        evidence[f"median_base_{cls.lower()}"] = median
        evidence[f"n_{cls.lower()}"] = len(values)
        if abs(median - ref) > 0.25:
            flag = True
            evidence[f"ref_{cls.lower()}"] = ref
    return {"flag": flag, "type": "L-Z" if flag else "L-NONE", "evidence": evidence}


# Typical Car (length, width, height) in metres from README
TYPICAL_CAR = {"l": 4.42, "w": 1.80, "h": 1.55}
MIN_CLASS_SAMPLES = 5
MAX_BASE_OFFSET = 0.25
MAX_XY_OFFSET = 0.25
MAX_OUTSIDE_TABLE_RATIO = 0.15
MAX_CAR_MEDIAN_DEV = 0.10
CYCLIST_NEIGHBOR_RADIUS = 8.0
OPPOSITE_YAW_DEG = 135.0
MAX_OPPOSITE_YAW_RATIO = 0.25
MIN_POINTS_FOR_XY = 10
FLAG_RATE_LIMITS = {"E2": 0.20, "E3": 0.10, "E6": 0.25}


def _angle_diff_deg(a, b):
    """Smallest angular difference between two headings in radians, returned in degrees."""
    diff = (a - b + math.pi) % math.tau - math.pi
    return abs(math.degrees(diff))


def _boxes_by_class(lot):
    """Group boxes by label while preserving SIZES order."""
    return {cls: [b for b in lot if b["label"] == cls] for cls in SIZES}


def batch_rule_ground_offset(lot, ctx):
    """Median (box base - local ground_z) per class. Flags L-Z when |median| > 0.25 m."""
    evidence, flag = {}, False
    for cls, boxes in _boxes_by_class(lot).items():
        offsets = []
        for b in boxes:
            ground = ctx.ground_z(b)
            if ground is not None:
                offsets.append(base(b) - ground)
        if len(offsets) < MIN_CLASS_SAMPLES:
            continue
        median = round(statistics.median(offsets), 3)
        key = cls.lower()
        evidence[f"median_ground_offset_{key}"] = median
        evidence[f"n_ground_{key}"] = len(offsets)
        if abs(median) > MAX_BASE_OFFSET:
            flag = True
            evidence[f"flag_ground_{key}"] = True
    return {"flag": flag, "type": "L-Z" if flag else "L-NONE", "evidence": evidence}


def batch_rule_size(lot, ctx):
    """Median l/w/h and Table 4.3 in-range ratio per class. Flags L-SIZE on batch shift."""
    evidence, flagged_classes = {}, []
    for cls, boxes in _boxes_by_class(lot).items():
        if len(boxes) < MIN_CLASS_SAMPLES:
            continue
        bounds = SIZES[cls]
        medians = {k: round(statistics.median(b[k] for b in boxes), 3) for k in "lwh"}
        inside = sum(
            all(low <= b[k] <= high for k, (low, high) in zip("lwh", bounds))
            for b in boxes
        )
        in_ratio = round(inside / len(boxes), 3)
        key = cls.lower()
        evidence[f"n_{key}"] = len(boxes)
        evidence[f"median_{key}_lwh"] = [medians["l"], medians["w"], medians["h"]]
        evidence[f"in_table_4_3_{key}"] = in_ratio

        out_of_table = (1.0 - in_ratio) > MAX_OUTSIDE_TABLE_RATIO
        median_outside = any(
            not (low <= medians[k] <= high) for k, (low, high) in zip("lwh", bounds)
        )
        car_dev = cls == "Car" and any(
            abs(medians[k] - ref) / ref > MAX_CAR_MEDIAN_DEV
            for k, ref in TYPICAL_CAR.items()
        )
        if out_of_table or median_outside or car_dev:
            flagged_classes.append(cls)
    if flagged_classes:
        evidence["flagged_classes"] = flagged_classes
    flag = bool(flagged_classes)
    return {"flag": flag, "type": "L-SIZE" if flag else "L-NONE", "evidence": evidence}


def batch_rule_xy_offset(lot, ctx):
    """Median offset between box center and centroid of enclosed LiDAR points (world and box frame)."""
    dxs, dys, dus, dvs = [], [], [], []
    for b in lot:
        pts = ctx.points_in(b)
        if len(pts) < MIN_POINTS_FOR_XY:
            continue
        dx = float(pts[:, 0].mean()) - b["x"]
        dy = float(pts[:, 1].mean()) - b["y"]
        c, s = math.cos(b["yaw"]), math.sin(b["yaw"])
        dxs.append(dx)
        dys.append(dy)
        dus.append(c * dx + s * dy)
        dvs.append(-s * dx + c * dy)
    if len(dxs) < MIN_CLASS_SAMPLES:
        return {"flag": False, "type": "L-NONE", "evidence": {"n_valid": len(dxs)}}
    med_dx = round(statistics.median(dxs), 3)
    med_dy = round(statistics.median(dys), 3)
    med_du = round(statistics.median(dus), 3)
    med_dv = round(statistics.median(dvs), 3)
    evidence = {
        "n_valid": len(dxs),
        "median_dx": med_dx,
        "median_dy": med_dy,
        "median_du": med_du,
        "median_dv": med_dv,
    }
    flag = max(abs(med_dx), abs(med_dy), abs(med_du), abs(med_dv)) > MAX_XY_OFFSET
    return {"flag": flag, "type": "L-XY" if flag else "L-NONE", "evidence": evidence}


def batch_rule_cyclist_yaw(lot, ctx):
    """Share of Cyclists oriented > 135 deg from their nearest Car within 8 m (needs camera check)."""
    n_pairs, n_opposite = 0, 0
    for b in lot:
        if b["label"] != "Cyclist":
            continue
        cars = [o for o in ctx.neighbors(b, CYCLIST_NEIGHBOR_RADIUS) if o["label"] == "Car"]
        if not cars:
            continue
        nearest = min(cars, key=lambda o: math.hypot(o["x"] - b["x"], o["y"] - b["y"]))
        n_pairs += 1
        if _angle_diff_deg(b["yaw"], nearest["yaw"]) > OPPOSITE_YAW_DEG:
            n_opposite += 1
    ratio = round(n_opposite / n_pairs, 3) if n_pairs else None
    evidence = {"n_pairs": n_pairs, "n_opposite": n_opposite, "opposite_ratio": ratio}
    flag = n_pairs >= MIN_CLASS_SAMPLES and ratio >= MAX_OPPOSITE_YAW_RATIO
    return {"flag": flag, "type": "L-YAW" if flag else "L-NONE", "evidence": evidence}


def batch_rule_flag_rates(lot, ctx):
    """Per-lot warning rates for box rules (E2, E3, E6) against audit_plan thresholds."""
    if not lot:
        return {"flag": False, "type": "L-NONE", "evidence": {"n_boxes": 0}}
    counts = {code: 0 for code in FLAG_RATE_LIMITS}
    rules = (rule_base, rule_size, rule_points)
    for b in lot:
        seen = set()
        for rule in rules:
            seen.update(rule(b, ctx))
        for code in seen:
            if code in counts:
                counts[code] += 1
    n = len(lot)
    evidence = {"n_boxes": n}
    over = []
    for code, limit in FLAG_RATE_LIMITS.items():
        rate = round(counts[code] / n, 3)
        evidence[f"rate_{code}"] = rate
        if rate > limit:
            over.append(code)
    if over:
        evidence["over_threshold"] = over
    flag = bool(over)
    return {"flag": flag, "type": "L-OTHER" if flag else "L-NONE", "evidence": evidence}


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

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
    """L-Z: median box base per class vs REF_BASE AND local ground_z, plus E2 rate."""
    evidence, flag = {}, False
    for cls, ref in REF_BASE.items():
        group = [b for b in lot if b["label"] == cls]
        if len(group) < 5:
            continue
        values = [base(b) for b in group]
        median = round(statistics.median(values), 3)
        gdiffs = [base(b) - gz for b in group if (gz := ctx.ground_z(b)) is not None]
        med_gdiff = round(statistics.median(gdiffs), 3) if gdiffs else None
        e2_rate = round(sum(bool(rule_base(b, ctx)) for b in group) / len(group), 3)
        key = cls.lower()
        evidence[f"median_base_{key}"] = median
        evidence[f"n_{key}"] = len(group)
        evidence[f"e2_rate_{key}"] = e2_rate
        if med_gdiff is not None:
            evidence[f"median_base_minus_ground_{key}"] = med_gdiff
        # Require both reference shift and local ground shift (> 0.35 m, n >= 10) to avoid curb/terrain false flags.
        if len(group) >= 10 and abs(median - ref) > 0.35 and med_gdiff is not None and abs(med_gdiff) > 0.35:
            flag = True
            evidence[f"ref_{key}"] = ref
    return {"flag": flag, "type": "L-Z" if flag else "L-NONE", "evidence": evidence}


def batch_rule_size(lot, ctx):
    """L-SIZE: median l/w/h per class vs Table 4.3 bounds, in-table ratio, and E3 rate."""
    evidence, flag = {}, False
    for cls, bounds in SIZES.items():
        group = [b for b in lot if b["label"] == cls]
        if len(group) < 5:
            continue
        meds = [round(statistics.median(b[k] for b in group), 3) for k in "lwh"]
        inside = sum(all(lo <= b[k] <= hi for k, (lo, hi) in zip("lwh", bounds)) for b in group)
        in_rate = round(inside / len(group), 3)
        e3_rate = round(sum(bool(rule_size(b, ctx)) for b in group) / len(group), 3)
        outside_dims = sum(not (lo <= m <= hi) for m, (lo, hi) in zip(meds, bounds))
        key = cls.lower()
        evidence[f"median_lwh_{key}"] = meds
        evidence[f"in_table_43_{key}"] = in_rate
        evidence[f"e3_rate_{key}"] = e3_rate
        evidence[f"n_{key}"] = len(group)
        if len(group) >= 15 and in_rate < 0.25 and (e3_rate >= 0.30 or outside_dims >= 2):
            flag = True
    return {"flag": flag, "type": "L-SIZE" if flag else "L-NONE", "evidence": evidence}


def batch_rule_xy(lot, ctx):
    """L-XY: systematic horizontal center offset between box center and internal LiDAR points."""
    evidence, flag = {}, False
    for cls in ("Cyclist", "Pedestrian", "Car"):
        group = [b for b in lot if b["label"] == cls]
        if len(group) < 5:
            continue
        dxs, dys = [], []
        pos_x, neg_x, pos_y, neg_y = [], [], [], []
        e6_cnt = 0
        for b in group:
            pts = ctx.points_in(b)
            if len(pts) < 5:
                e6_cnt += 1
                continue
            gz = ctx.ground_z(b)
            above = pts[pts[:, 2] >= gz + 0.25] if gz is not None else pts
            use = above if len(above) >= 5 else pts
            dx = b["x"] - float(np.median(use[:, 0]))
            dy = b["y"] - float(np.median(use[:, 1]))
            dxs.append(dx)
            dys.append(dy)
            if cls == "Car" and len(use) >= 15:
                px, py = use[:, 0], use[:, 1]
                cx = 0.5 * (float(np.percentile(px, 5)) + float(np.percentile(px, 95)))
                cy = 0.5 * (float(np.percentile(py, 5)) + float(np.percentile(py, 95)))
                if b["x"] > 3.0:
                    pos_x.append(b["x"] - cx)
                elif b["x"] < -3.0:
                    neg_x.append(b["x"] - cx)
                if b["y"] > 3.0:
                    pos_y.append(b["y"] - cy)
                elif b["y"] < -3.0:
                    neg_y.append(b["y"] - cy)
        key = cls.lower()
        evidence[f"e6_rate_{key}"] = round(e6_cnt / len(group), 3)
        if len(dxs) < 5:
            continue
        mdx, mdy = round(statistics.median(dxs), 3), round(statistics.median(dys), 3)
        dist = round(math.hypot(mdx, mdy), 3)
        evidence[f"median_dxy_{key}"] = [mdx, mdy]
        evidence[f"dxy_norm_{key}"] = dist
        if cls in ("Cyclist", "Pedestrian") and len(dxs) >= 15 and dist > 0.22:
            flag = True
        if cls == "Car" and len(pos_x) >= 10 and len(neg_x) >= 10 and len(pos_y) >= 10 and len(neg_y) >= 10:
            # Average opposite-side cars to cancel one-sided LiDAR surface occlusion bias.
            bal_dx = round(0.5 * (statistics.median(pos_x) + statistics.median(neg_x)), 3)
            bal_dy = round(0.5 * (statistics.median(pos_y) + statistics.median(neg_y)), 3)
            bal_dist = round(math.hypot(bal_dx, bal_dy), 3)
            evidence["balanced_dxy_car"] = [bal_dx, bal_dy]
            evidence["balanced_dxy_norm_car"] = bal_dist
            if bal_dist > 0.30:
                flag = True
    return {"flag": flag, "type": "L-XY" if flag else "L-NONE", "evidence": evidence}


def batch_rule_yaw(lot, ctx):
    """L-YAW: Cyclist heading flips vs nearest Car within 8 m and vs right-hand lane direction."""
    cyclists = [b for b in lot if b["label"] == "Cyclist"]
    opp_car, total_car = 0, 0
    opp_lane, total_lane = 0, 0
    for b in cyclists:
        cars = [nb for nb in ctx.neighbors(b, 8.0) if nb["label"] == "Car"]
        if cars:
            near = min(cars, key=lambda o: math.hypot(o["x"] - b["x"], o["y"] - b["y"]))
            diff = abs(b["yaw"] - near["yaw"]) % math.tau
            diff = min(diff, math.tau - diff)
            total_car += 1
            if math.degrees(diff) > 135.0:
                opp_car += 1
        if abs(math.cos(b["yaw"])) > 0.7 and abs(b["y"]) > 1.5:
            total_lane += 1
            # Right-hand traffic in LiDAR frame (+x forward, +y left): y < 0 moves +x, y > 0 moves -x.
            if (b["y"] < 0 and math.cos(b["yaw"]) < 0) or (b["y"] > 0 and math.cos(b["yaw"]) > 0):
                opp_lane += 1
    opp_car_rate = round(opp_car / total_car, 3) if total_car else None
    opp_lane_rate = round(opp_lane / total_lane, 3) if total_lane else None
    evidence = {
        "n_cyclist": len(cyclists),
        "opp_car8": f"{opp_car}/{total_car}",
        "opp_car8_rate": opp_car_rate,
        "opp_lane": f"{opp_lane}/{total_lane}",
        "opp_lane_rate": opp_lane_rate,
    }
    flag = bool(
        (total_car >= 5 and opp_car_rate > 0.50)
        or (total_car >= 5 and opp_car_rate >= 0.40 and total_lane >= 10 and opp_lane_rate >= 0.70)
        or (total_lane >= 10 and opp_lane_rate >= 0.75)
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

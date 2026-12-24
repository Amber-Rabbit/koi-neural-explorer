#!/usr/bin/env python3
"""Strict validator for data/koi-neural-explorer.json.

Checks: schema completeness, bilingual fields, sensor counts (12-18 per modality),
coordinate bounds on the ellipsoid shell (rx=1.0, ry=0.82, rz=1.22), anatomical lobe
tags, zero purple/violet colours, verified benchmark / checkpoint / metadata values,
official upstream links, non-clinical disclaimer, and absence of private references.

Usage: python scripts/validate_dataset.py [path/to/json]
Exit code 0 = all checks passed.
"""
from __future__ import annotations

import colorsys
import json
import re
import sys
from pathlib import Path

RX, RY, RZ = 1.0, 0.82, 1.22
PALETTE = {"#1E3F44", "#B03A2E", "#9E7D3E", "#2E6F73", "#C86D44"}
LOBES = {"Prefrontal", "Temporal", "Parietal", "Occipital", "Motor", "Limbic"}
MODALITY_IDS = ["eeg", "meg", "ieeg", "fmri", "fnirs"]

EXPECTED_BENCHMARKS = {
    "meg_text_decoding": (71.0, "Brain2Qwerty", 63.0),
    "single_trial_visual_decoding": (15.9, "Random baseline", 1.0),
    "full_night_sleep_staging": (79.0, None, None),
    "unseen_patient_seizure_detection": (82.0, "Dedicated baselines", 63.0),
}
EXPECTED_CHECKPOINTS = {"xtiny": "1.6M", "tiny": "5.3M", "small": "21M", "base": "85M"}
EXPECTED_LINKS = {
    "walkthrough_3d": "https://aidemos.atmeta.com/universal-brain/blog/",
    "upstream_repo": "https://github.com/facebookresearch/universal-brain",
    "amber_fork": "https://github.com/Amber-Rabbit/universal-brain",
    "paper": "https://github.com/facebookresearch/universal-brain/blob/main/paper",
    "weights": "https://huggingface.co/facebook/universal-brain-base",
}
FORBIDDEN_WORDS = ["camh", "seiment", "purple", "violet", "lavender", "lilac", "mauve"]

errors: list[str] = []
passed: list[str] = []


def check(cond, msg):
    (passed if cond else errors).append(msg)


def ellipsoid_radius(p):
    x, y, z = p
    return ((x / RX) ** 2 + (y / RY) ** 2 + (z / RZ) ** 2) ** 0.5


def is_purple(hex_color):
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    hue, light, sat = colorsys.rgb_to_hls(r, g, b)
    return sat > 0.12 and 250 <= hue * 360 <= 320


def check_point(p, label, expected_radius):
    ok = isinstance(p, list) and len(p) == 3 and all(isinstance(v, (int, float)) for v in p)
    check(ok, f"{label}: position is [x, y, z]")
    if not ok:
        return
    check(abs(p[0]) <= RX + 1e-6 and abs(p[1]) <= RY + 1e-6 and abs(p[2]) <= RZ + 1e-6,
          f"{label}: within ellipsoid bounding box")
    check(abs(ellipsoid_radius(p) - expected_radius) < 2e-3,
          f"{label}: lies at shell_radius {expected_radius}")


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "data" / "koi-neural-explorer.json"
    raw = path.read_text(encoding="utf-8")
    data = json.loads(raw)

    # top-level schema
    for key in ["metadata", "modalities", "cortical_regions", "benchmarks", "checkpoints"]:
        check(key in data, f"top-level key '{key}' present")

    meta = data.get("metadata", {})
    for key in ["title_en", "title_zh", "upstream", "licenses", "disclaimer_en", "disclaimer_zh", "coordinate_system"]:
        check(key in meta, f"metadata.{key} present")
    up = meta.get("upstream", {})
    check(up.get("release_date") == "2026-12-09", "upstream release date 2026-12-09")
    check(up.get("pretraining_hours") == 113000, "pretraining hours 113,000")
    check(up.get("pretraining_participants") == "35,000+", "participants 35,000+")
    check(up.get("pretraining_studies") == 526, "studies 526")
    check(up.get("neuralbench_tasks") == 74 and up.get("neuralbench_baselines") == 60, "NeuralBench 74 tasks / 60 baselines")
    check(up.get("links") == EXPECTED_LINKS, "official upstream links exact")
    lic = meta.get("licenses", {})
    check(lic.get("upstream_code") == "MIT" and str(lic.get("upstream_weights", "")).startswith("CC BY-NC 4.0"),
          "licenses MIT code / CC BY-NC 4.0 weights")
    shell = meta.get("coordinate_system", {}).get("brain_shell", {})
    check((shell.get("rx"), shell.get("ry"), shell.get("rz")) == (RX, RY, RZ), "brain shell rx=1.0 ry=0.82 rz=1.22")
    check("clinical diagnosis" in meta.get("disclaimer_en", "") and "临床诊断" in meta.get("disclaimer_zh", ""),
          "non-clinical disclaimer present (EN/ZH)")

    # modalities
    mods = data.get("modalities", [])
    check([m.get("id") for m in mods] == MODALITY_IDS, "5 modalities in order eeg/meg/ieeg/fmri/fnirs")
    colors = set()
    for m in mods:
        mid = m.get("id")
        for key in ["id", "name_en", "name_zh", "signal_type", "temporal_scale", "spatial_scale", "color",
                    "psychology_research_focus_en", "psychology_research_focus_zh", "sensors"]:
            check(key in m and m[key] not in ("", None, []), f"{mid}.{key} present")
        check(m.get("color", "").upper() in PALETTE, f"{mid}.color in Digital Jiangnan palette")
        colors.add(m.get("color", "").upper())
        ss = m.get("sensors", [])
        check(12 <= len(ss) <= 18, f"{mid}: {len(ss)} sensors (12-18)")
        ids = [s.get("id") for s in ss]
        check(len(ids) == len(set(ids)), f"{mid}: sensor ids unique")
        for s in ss:
            lbl = f"{mid}/{s.get('id')}"
            for key in ["id", "label", "position", "hemisphere", "lobe", "placement", "shell_radius"]:
                check(key in s, f"{lbl}.{key} present")
            check(s.get("lobe") in LOBES, f"{lbl}: lobe tag '{s.get('lobe')}' valid")
            check_point(s.get("position"), lbl, s.get("shell_radius", -1))
        check(len({s.get("hemisphere") for s in ss} & {"left", "right"}) == 2 or mid == "ieeg",
              f"{mid}: bilateral layout")
    check(len(colors) == 5, "5 distinct modality colors")

    # cortical regions
    regs = data.get("cortical_regions", [])
    check(len(regs) == 8, f"8 cortical/limbic regions (found {len(regs)})")
    for r in regs:
        lbl = f"region/{r.get('id')}"
        for key in ["id", "name_en", "name_zh", "lobe", "position", "latency_window_en", "latency_window_zh"]:
            check(key in r and r[key] not in ("", None), f"{lbl}.{key} present")
        check(r.get("lobe") in LOBES, f"{lbl}: lobe tag valid")
        check_point(r.get("position"), lbl, r.get("shell_radius", -1))
    names = " ".join(r.get("name_en", "").lower() for r in regs)
    for topic in ["visual", "auditory", "motor", "broca", "wernicke", "amygdala"]:
        check(topic in names, f"regions cover {topic}")

    # benchmarks
    bms = {b.get("id"): b for b in data.get("benchmarks", [])}
    check(set(bms) == set(EXPECTED_BENCHMARKS), "4 verified benchmark tasks present")
    for bid, (mv, bn, bv) in EXPECTED_BENCHMARKS.items():
        b = bms.get(bid, {})
        check(b.get("model_value") == mv and b.get("baseline_name") == bn and b.get("baseline_value") == bv,
              f"benchmark {bid}: {mv}% vs {bn} {bv}")
        check(bool(b.get("name_zh")), f"benchmark {bid}: bilingual name")

    # checkpoints
    cps = {c.get("id"): c for c in data.get("checkpoints", [])}
    check(set(cps) == set(EXPECTED_CHECKPOINTS), "4 checkpoints xtiny/tiny/small/base")
    for cid, p in EXPECTED_CHECKPOINTS.items():
        c = cps.get(cid, {})
        check(c.get("parameters") == p, f"checkpoint {cid}: {p} params")
        check(bool(c.get("use_case_en")) and bool(c.get("use_case_zh")), f"checkpoint {cid}: CPU/Colab guidance EN/ZH")

    # colours across the whole file
    hexes = re.findall(r"#[0-9a-fA-F]{3,8}\b", raw)
    bad = [h for h in hexes if is_purple(h)]
    check(not bad, f"zero purple/violet hex codes ({len(hexes)} hex codes scanned)")
    check(all(h.upper() in PALETTE for h in hexes), "every hex code belongs to the palette")

    low = raw.lower()
    for w in FORBIDDEN_WORDS:
        check(w not in low, f"no forbidden/private term '{w}'")
    check("锦鲤工作室" not in raw, "studio name not misspelled")

    for msg in errors:
        print("FAIL", msg)
    print(f"checks passed: {len(passed)} / {len(passed) + len(errors)}")
    if errors:
        print("VALIDATION FAILED")
        return 1
    print("VALIDATION OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Reproducible generator for data/koi-neural-explorer.json.

Koi Neural Explorer - Amber Hu's personal adaptation of Meta FAIR's open-source
Universal Brain Model (upstream code MIT, weights CC BY-NC 4.0).

Usage:  python scripts/build_dataset.py [--out data/koi-neural-explorer.json]

Every reported model / benchmark figure below is transcribed from Amber Hu's
"Meta Universal Brain Model" study document, which summarises Meta FAIR's release.
Sensor and cortical coordinates are a SCHEMATIC layout for visualisation on a
bilateral ellipsoid brain shell (rx=1.0, ry=0.82, rz=1.22). They are NOT measured
electrode positions and NOT subject-specific anatomy.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

RX, RY, RZ = 1.0, 0.82, 1.22  # bilateral ellipsoid brain shell radii

# Coordinate frame (Three.js friendly): +x = right, +y = superior (up), +z = anterior (front).


def shell_point(direction, radius=1.0):
    """Scale a direction vector so the point lies on the ellipsoid (radius=1) or inside it."""
    x, y, z = direction
    n = math.sqrt((x / RX) ** 2 + (y / RY) ** 2 + (z / RZ) ** 2)
    k = radius / n
    return [round(x * k, 4), round(y * k, 4), round(z * k, 4)]


def hemisphere(x):
    if abs(x) < 1e-6:
        return "midline"
    return "right" if x > 0 else "left"


def sensors(rows, placement, radius=1.0):
    out = []
    for label, direction, lobe in rows:
        p = shell_point(direction, radius)
        out.append({
            "id": label,
            "label": label,
            "position": p,
            "hemisphere": hemisphere(p[0]),
            "lobe": lobe,
            "placement": placement,
            "shell_radius": radius,
        })
    return out


# ---------------------------------------------------------------- modalities
EEG_1020 = [  # international 10-20 labels, schematic directions
    ("Fp1", (-0.30, 0.25, 0.95), "Prefrontal"),
    ("Fp2", (0.30, 0.25, 0.95), "Prefrontal"),
    ("F7", (-0.80, 0.10, 0.55), "Temporal"),
    ("F3", (-0.40, 0.55, 0.55), "Prefrontal"),
    ("Fz", (0.00, 0.60, 0.60), "Prefrontal"),
    ("F4", (0.40, 0.55, 0.55), "Prefrontal"),
    ("F8", (0.80, 0.10, 0.55), "Temporal"),
    ("T7", (-1.00, -0.05, 0.00), "Temporal"),
    ("C3", (-0.55, 0.75, 0.00), "Motor"),
    ("Cz", (0.00, 1.00, 0.00), "Motor"),
    ("C4", (0.55, 0.75, 0.00), "Motor"),
    ("T8", (1.00, -0.05, 0.00), "Temporal"),
    ("P7", (-0.80, 0.10, -0.55), "Parietal"),
    ("P3", (-0.40, 0.55, -0.55), "Parietal"),
    ("Pz", (0.00, 0.65, -0.65), "Parietal"),
    ("P4", (0.40, 0.55, -0.55), "Parietal"),
    ("P8", (0.80, 0.10, -0.55), "Parietal"),
    ("Oz", (0.00, 0.20, -1.00), "Occipital"),
]

MEG_HELMET = [
    ("MEG-LF1", (-0.35, 0.30, 0.95), "Prefrontal"),
    ("MEG-RF1", (0.35, 0.30, 0.95), "Prefrontal"),
    ("MEG-LF2", (-0.55, 0.60, 0.60), "Prefrontal"),
    ("MEG-RF2", (0.55, 0.60, 0.60), "Prefrontal"),
    ("MEG-MF", (0.00, 0.55, 0.75), "Prefrontal"),
    ("MEG-LT1", (-1.00, 0.05, 0.30), "Temporal"),
    ("MEG-RT1", (1.00, 0.05, 0.30), "Temporal"),
    ("MEG-LT2", (-1.00, 0.00, -0.30), "Temporal"),
    ("MEG-RT2", (1.00, 0.00, -0.30), "Temporal"),
    ("MEG-LC", (-0.50, 0.85, 0.00), "Motor"),
    ("MEG-RC", (0.50, 0.85, 0.00), "Motor"),
    ("MEG-MC", (0.00, 1.00, 0.05), "Motor"),
    ("MEG-LP", (-0.50, 0.60, -0.60), "Parietal"),
    ("MEG-RP", (0.50, 0.60, -0.60), "Parietal"),
    ("MEG-LO", (-0.35, 0.25, -1.00), "Occipital"),
    ("MEG-RO", (0.35, 0.25, -1.00), "Occipital"),
]

# iEEG: schematic cortical grid + strip contacts; depth contacts handled separately (inside shell).
IEEG_CORTICAL = [
    ("G-A1", (-0.75, 0.35, 0.65), "Prefrontal"),
    ("G-A2", (-0.60, 0.60, 0.55), "Prefrontal"),
    ("G-B1", (-0.60, 0.80, 0.05), "Motor"),
    ("G-B2", (-0.75, 0.60, 0.00), "Motor"),
    ("S-T1", (-0.98, -0.05, 0.35), "Temporal"),
    ("S-T2", (-1.00, -0.10, 0.05), "Temporal"),
    ("S-T3", (-0.98, -0.10, -0.25), "Temporal"),
    ("S-T4", (-0.90, -0.05, -0.50), "Temporal"),
    ("G-C1", (-0.55, 0.65, -0.55), "Parietal"),
    ("G-C2", (-0.75, 0.40, -0.60), "Parietal"),
    ("S-O1", (-0.40, 0.20, -1.00), "Occipital"),
    ("S-O2", (-0.20, 0.05, -1.00), "Occipital"),
]
IEEG_DEPTH = [  # depth electrode contacts toward medial temporal / limbic structures
    ("D-H1", (-0.45, -0.30, -0.10), "Limbic", 0.55),
    ("D-H2", (-0.40, -0.28, -0.25), "Limbic", 0.50),
    ("D-A1", (-0.40, -0.30, 0.05), "Limbic", 0.50),
    ("D-A2", (-0.35, -0.32, -0.02), "Limbic", 0.45),
]

FMRI_PARCELS = [  # schematic parcel centroids
    ("fMRI-DLPFC-L", (-0.55, 0.55, 0.70), "Prefrontal", 1.0),
    ("fMRI-DLPFC-R", (0.55, 0.55, 0.70), "Prefrontal", 1.0),
    ("fMRI-mPFC", (0.00, 0.30, 0.95), "Prefrontal", 1.0),
    ("fMRI-M1-L", (-0.50, 0.85, 0.00), "Motor", 1.0),
    ("fMRI-M1-R", (0.50, 0.85, 0.00), "Motor", 1.0),
    ("fMRI-STG-L", (-1.00, -0.05, -0.10), "Temporal", 1.0),
    ("fMRI-STG-R", (1.00, -0.05, -0.10), "Temporal", 1.0),
    ("fMRI-IPS-L", (-0.45, 0.70, -0.60), "Parietal", 1.0),
    ("fMRI-IPS-R", (0.45, 0.70, -0.60), "Parietal", 1.0),
    ("fMRI-PCC", (0.00, 0.45, -0.70), "Parietal", 0.75),
    ("fMRI-V1", (0.00, 0.10, -1.00), "Occipital", 1.0),
    ("fMRI-VTC-L", (-0.45, -0.40, -0.70), "Occipital", 1.0),
    ("fMRI-VTC-R", (0.45, -0.40, -0.70), "Occipital", 1.0),
    ("fMRI-AMY-L", (-0.35, -0.30, 0.05), "Limbic", 0.45),
    ("fMRI-AMY-R", (0.35, -0.30, 0.05), "Limbic", 0.45),
    ("fMRI-HIP-L", (-0.45, -0.30, -0.20), "Limbic", 0.55),
]

FNIRS_PAIRS = [  # schematic source-detector pair midpoints, prefrontal / temporal emphasis
    ("fNIRS-01", (-0.20, 0.30, 1.00), "Prefrontal"),
    ("fNIRS-02", (0.20, 0.30, 1.00), "Prefrontal"),
    ("fNIRS-03", (-0.45, 0.40, 0.85), "Prefrontal"),
    ("fNIRS-04", (0.45, 0.40, 0.85), "Prefrontal"),
    ("fNIRS-05", (-0.30, 0.65, 0.70), "Prefrontal"),
    ("fNIRS-06", (0.30, 0.65, 0.70), "Prefrontal"),
    ("fNIRS-07", (0.00, 0.50, 0.85), "Prefrontal"),
    ("fNIRS-08", (-0.70, 0.30, 0.65), "Prefrontal"),
    ("fNIRS-09", (0.70, 0.30, 0.65), "Prefrontal"),
    ("fNIRS-10", (-0.95, 0.05, 0.40), "Temporal"),
    ("fNIRS-11", (0.95, 0.05, 0.40), "Temporal"),
    ("fNIRS-12", (-1.00, 0.00, 0.00), "Temporal"),
    ("fNIRS-13", (1.00, 0.00, 0.00), "Temporal"),
    ("fNIRS-14", (-0.55, 0.80, 0.10), "Motor"),
]

PALETTE = {
    "ink_teal": "#1E3F44",
    "cinnabar": "#B03A2E",
    "antique_gold": "#9E7D3E",
    "lake_teal": "#2E6F73",
    "persimmon": "#C86D44",
}


def build_modalities():
    ieeg = sensors(IEEG_CORTICAL, "cortical_surface")
    for label, d, lobe, r in IEEG_DEPTH:
        ieeg += sensors([(label, d, lobe)], "depth", r)
    fmri = []
    for label, d, lobe, r in FMRI_PARCELS:
        fmri += sensors([(label, d, lobe)], "parcel_centroid" if r == 1.0 else "subcortical_centroid", r)
    return [
        {
            "id": "eeg",
            "name_en": "EEG",
            "full_name_en": "Electroencephalography",
            "name_zh": "脑电图",
            "signal_type": "Scalp electrical activity",
            "signal_type_zh": "头皮电活动",
            "temporal_scale": "Millisecond temporal precision",
            "temporal_scale_zh": "毫秒级时间精度",
            "spatial_scale": "Scalp-level spatial resolution (schematic montage)",
            "spatial_scale_zh": "头皮层面空间分辨率（示意电极布局）",
            "color": PALETTE["ink_teal"],
            "psychology_research_focus_en": "Sleep-stage research across a full night, attention and cognitive-load paradigms, emotion-related event-related potentials.",
            "psychology_research_focus_zh": "整夜睡眠分期研究、注意与认知负荷范式、情绪相关事件相关电位。",
            "sensors": sensors(EEG_1020, "scalp"),
        },
        {
            "id": "meg",
            "name_en": "MEG",
            "full_name_en": "Magnetoencephalography",
            "name_zh": "脑磁图",
            "signal_type": "Magnetic fields from neural currents",
            "signal_type_zh": "神经电流产生的磁场",
            "temporal_scale": "Millisecond-scale temporal resolution",
            "temporal_scale_zh": "毫秒级时间分辨率",
            "spatial_scale": "Whole-head sensor helmet (schematic)",
            "spatial_scale_zh": "全头传感器头盔（示意）",
            "color": PALETTE["cinnabar"],
            "psychology_research_focus_en": "Language and typing decoding from MEG, the timing of auditory and visual processing.",
            "psychology_research_focus_zh": "基于 MEG 的语言与打字解码、听觉与视觉加工的时间进程。",
            "sensors": sensors(MEG_HELMET, "helmet"),
        },
        {
            "id": "ieeg",
            "name_en": "iEEG",
            "full_name_en": "Intracranial EEG",
            "name_zh": "颅内脑电图",
            "signal_type": "Direct cortical and depth electrode recordings",
            "signal_type_zh": "皮层与深部电极的直接记录",
            "temporal_scale": "Millisecond-scale temporal resolution",
            "temporal_scale_zh": "毫秒级时间分辨率",
            "spatial_scale": "Local cortical and depth contacts (schematic)",
            "spatial_scale_zh": "局部皮层与深部触点（示意）",
            "color": PALETTE["antique_gold"],
            "psychology_research_focus_en": "Local cortical responses in memory and language research, medial temporal (limbic) activity.",
            "psychology_research_focus_zh": "记忆与语言研究中的局部皮层反应、内侧颞叶（边缘系统）活动。",
            "sensors": ieeg,
        },
        {
            "id": "fmri",
            "name_en": "fMRI",
            "full_name_en": "Functional Magnetic Resonance Imaging",
            "name_zh": "功能性磁共振成像",
            "signal_type": "High-resolution whole-brain hemodynamic activity",
            "signal_type_zh": "高分辨率全脑血流动力学活动",
            "temporal_scale": "Slow hemodynamic time scale",
            "temporal_scale_zh": "较慢的血流动力学时间尺度",
            "spatial_scale": "High-resolution whole-brain coverage incl. subcortical structures",
            "spatial_scale_zh": "高分辨率全脑覆盖，含皮层下结构",
            "color": PALETTE["lake_teal"],
            "psychology_research_focus_en": "Single-trial visual decoding, emotion and memory networks, default-mode and cognitive-control regions.",
            "psychology_research_focus_zh": "单试次视觉解码、情绪与记忆网络、默认模式与认知控制脑区。",
            "sensors": fmri,
        },
        {
            "id": "fnirs",
            "name_en": "fNIRS",
            "full_name_en": "Functional Near-Infrared Spectroscopy",
            "name_zh": "功能性近红外光谱",
            "signal_type": "Portable optical blood-oxygenation measurements",
            "signal_type_zh": "便携式光学血氧测量",
            "temporal_scale": "Slow hemodynamic time scale",
            "temporal_scale_zh": "较慢的血流动力学时间尺度",
            "spatial_scale": "Cortical surface under source-detector pairs (schematic)",
            "spatial_scale_zh": "光源-探测器对下方的皮层表面（示意）",
            "color": PALETTE["persimmon"],
            "psychology_research_focus_en": "Portable prefrontal cognitive-load and attention research in naturalistic settings.",
            "psychology_research_focus_zh": "自然情境下便携式前额叶认知负荷与注意研究。",
            "sensors": sensors(FNIRS_PAIRS, "scalp_optode_pair"),
        },
    ]


# ------------------------------------------------------------ cortical loci
REGIONS = [
    ("v1", "Primary visual cortex (V1)", "初级视觉皮层（V1）", "Occipital", (0.0, 0.08, -1.0), 1.0,
     "Early visual processing window", "早期视觉加工时间窗"),
    ("vtc", "Ventral temporal cortex", "腹侧颞叶皮层", "Temporal", (-0.45, -0.40, -0.70), 1.0,
     "Later object / image representation window", "较晚的物体/图像表征时间窗"),
    ("a1", "Primary auditory cortex (A1)", "初级听觉皮层（A1）", "Temporal", (-1.0, 0.0, -0.10), 1.0,
     "Early auditory processing window", "早期听觉加工时间窗"),
    ("m1", "Primary motor cortex (M1)", "初级运动皮层（M1）", "Motor", (-0.50, 0.85, 0.0), 1.0,
     "Movement preparation and execution window", "动作准备与执行时间窗"),
    ("broca", "Broca's area (left inferior frontal)", "布罗卡区（左下额叶）", "Prefrontal", (-0.75, 0.25, 0.70), 1.0,
     "Language production window", "语言产生时间窗"),
    ("wernicke", "Wernicke's area (left posterior temporal)", "韦尼克区（左后颞叶）", "Temporal", (-0.95, 0.15, -0.45), 1.0,
     "Language comprehension window", "语言理解时间窗"),
    ("dlpfc", "Dorsolateral prefrontal cortex", "背外侧前额叶皮层", "Prefrontal", (0.55, 0.55, 0.70), 1.0,
     "Cognitive control / cognitive-load window", "认知控制/认知负荷时间窗"),
    ("amygdala", "Amygdala", "杏仁核", "Limbic", (-0.35, -0.30, 0.05), 0.45,
     "Emotion processing (slow hemodynamic and fast limbic responses)", "情绪加工（慢速血流动力学与快速边缘系统反应）"),
]


def build_regions():
    out = []
    for rid, en, zh, lobe, d, r, lat_en, lat_zh in REGIONS:
        p = shell_point(d, r)
        out.append({
            "id": rid,
            "name_en": en,
            "name_zh": zh,
            "lobe": lobe,
            "position": p,
            "hemisphere": hemisphere(p[0]),
            "shell_radius": r,
            "latency_window_en": lat_en,
            "latency_window_zh": lat_zh,
        })
    return out


def build():
    return {
        "metadata": {
            "project_id": "koi-neural-explorer",
            "title_en": "Koi Neural Explorer",
            "title_zh": "鲤·神经探索",
            "subtitle_en": "Interactive 3D multi-modality brain signal & psychology research lab",
            "subtitle_zh": "可交互 3D 多模态脑信号与心理学研究实验台",
            "author": "Amber Hu",
            "project_type_en": "Personal adaptation / open-source study project",
            "project_type_zh": "个人改编 / 开源研习项目",
            "schema_version": "1.0.0",
            "adaptation_focus_en": "Emotion, sleep staging and cognitive-load decoding across five brain-recording modalities.",
            "adaptation_focus_zh": "围绕情绪、睡眠分期与认知负荷解码的五种脑记录模态研习。",
            "upstream": {
                "name": "Meta FAIR Universal Brain Model",
                "released_by": "Meta FAIR",
                "release_date": "2026-12-09",
                "pretraining_hours": 113000,
                "pretraining_participants": "35,000+",
                "pretraining_studies": 526,
                "neuralbench_tasks": 74,
                "neuralbench_baselines": 60,
                "neuralbench_rank_en": "Ranked #1 across all 5 modalities on the 74-task NeuralBench suite vs 60 specialized baselines",
                "links": {
                    "walkthrough_3d": "https://aidemos.atmeta.com/universal-brain/blog/",
                    "upstream_repo": "https://github.com/facebookresearch/universal-brain",
                    "amber_fork": "https://github.com/Amber-Rabbit/universal-brain",
                    "paper": "https://github.com/facebookresearch/universal-brain/blob/main/paper",
                    "weights": "https://huggingface.co/facebook/universal-brain-base",
                },
                "citation": "Banville et al. (2026). Universal Brain Model: A unified architecture to scale with human brain activity. Meta FAIR.",
            },
            "licenses": {
                "this_repo": "MIT",
                "upstream_code": "MIT",
                "upstream_weights": "CC BY-NC 4.0 (non-commercial research)",
                "weights_note_en": "Model weights are not redistributed in this repository; download them from the official Hugging Face page.",
                "weights_note_zh": "本仓库不重新分发模型权重；请从官方 Hugging Face 页面下载。",
            },
            "coordinate_system": {
                "frame": "+x right, +y superior, +z anterior",
                "brain_shell": {"type": "bilateral_ellipsoid", "rx": RX, "ry": RY, "rz": RZ},
                "note_en": "Schematic normalized coordinates for visualisation only; not measured electrode positions or subject-specific anatomy. shell_radius 1.0 = on the cortical/scalp shell (MEG helmet sensors are projected onto the same shell); below 1.0 = depth/subcortical.",
                "note_zh": "仅为可视化用的示意归一化坐标，并非实测电极位置或个体解剖。shell_radius 为 1.0 表示位于皮层/头皮壳面（MEG 头盔传感器投影到同一壳面）；小于 1.0 表示深部/皮层下。",
            },
            "palette": PALETTE,
            "disclaimer_en": "Strictly educational and academic research use. Not a medical device; never for clinical diagnosis, treatment or any medical decision. Sensor layouts are schematic.",
            "disclaimer_zh": "仅用于教育与学术研究。非医疗器械；绝不用于临床诊断、治疗或任何医疗决策。传感器布局为示意图。",
        },
        "modalities": build_modalities(),
        "cortical_regions": build_regions(),
        "benchmarks": [
            {
                "id": "meg_text_decoding",
                "name_en": "MEG Neural Text Decoding",
                "name_zh": "MEG 神经文本解码",
                "modality": "meg",
                "metric_en": "Character accuracy",
                "metric_zh": "字符准确率",
                "model_value": 71.0,
                "unit": "%",
                "baseline_name": "Brain2Qwerty",
                "baseline_value": 63.0,
                "source": "Amber Hu study document / Meta FAIR walkthrough Section 06 (Typing)",
            },
            {
                "id": "single_trial_visual_decoding",
                "name_en": "Single-Trial Visual Decoding (100 candidates)",
                "name_zh": "单试次视觉解码（100 个候选）",
                "modality": None,
                "metric_en": "Top-1 accuracy",
                "metric_zh": "Top-1 准确率",
                "model_value": 15.9,
                "unit": "%",
                "baseline_name": "Random baseline",
                "baseline_value": 1.0,
                "candidates": 100,
                "source": "Amber Hu study document / Meta FAIR walkthrough Section 06 (Images)",
            },
            {
                "id": "full_night_sleep_staging",
                "name_en": "Full-Night Sleep Staging",
                "name_zh": "整夜睡眠分期",
                "modality": None,
                "metric_en": "Agreement with sleep specialists",
                "metric_zh": "与睡眠专家的一致性",
                "model_value": 79.0,
                "unit": "%",
                "baseline_name": None,
                "baseline_value": None,
                "source": "Amber Hu study document / Meta FAIR walkthrough Section 07",
            },
            {
                "id": "unseen_patient_seizure_detection",
                "name_en": "Unseen-Patient Seizure Detection (research benchmark)",
                "name_zh": "未见患者癫痫发作检测（研究基准）",
                "modality": None,
                "metric_en": "Detection rate",
                "metric_zh": "检出率",
                "model_value": 82.0,
                "unit": "%",
                "baseline_name": "Dedicated baselines",
                "baseline_value": 63.0,
                "source": "Amber Hu study document / Meta FAIR walkthrough Section 07",
            },
        ],
        "checkpoints": [
            {"id": "xtiny", "parameters": "1.6M", "parameters_millions": 1.6,
             "use_case_en": "Fast local prototyping, CPU testing, and Colab tutorials",
             "use_case_zh": "快速本地原型、CPU 测试与 Colab 教程",
             "hf_repo": "facebook/universal-brain-xtiny"},
            {"id": "tiny", "parameters": "5.3M", "parameters_millions": 5.3,
             "use_case_en": "Lightweight neural feature extraction on standard laptops",
             "use_case_zh": "标准笔记本上的轻量神经特征提取",
             "hf_repo": "facebook/universal-brain-tiny"},
            {"id": "small", "parameters": "21M", "parameters_millions": 21.0,
             "use_case_en": "Balanced accuracy and compute speed for lab fine-tuning",
             "use_case_zh": "实验室微调时准确率与计算速度的平衡",
             "hf_repo": "facebook/universal-brain-small"},
            {"id": "base", "parameters": "85M", "parameters_millions": 85.0,
             "use_case_en": "Full benchmark performance across all five modalities",
             "use_case_zh": "五种模态上的完整基准性能",
             "hf_repo": "facebook/universal-brain-base"},
        ],
        "hardware_note_en": "All four released checkpoints can run inference and tutorials on a standard laptop CPU or Google Colab without a GPU cluster.",
        "hardware_note_zh": "四个已发布的检查点均可在普通笔记本 CPU 或 Google Colab 上运行推理与教程，无需 GPU 集群。",
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    default_out = Path(__file__).resolve().parent.parent / "data" / "koi-neural-explorer.json"
    ap.add_argument("--out", type=Path, default=default_out)
    args = ap.parse_args()
    data = build()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {args.out} ({args.out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()

# Koi Neural Explorer · 鲤·神经探索

## Data Provenance & Independence Disclaimer

> **100% Independent Personal Open-Source Project · Strictly Non-Clinical**
>
> - This repository is an independent personal educational and research-visualization project created solely for academic study and interactive portfolio demonstration.
> - **Zero proprietary, employer, company, institutional, clinical, or patient data** is used anywhere in this repository, its datasets, or its demos.
> - All content is compiled exclusively from **public open-source literature, published academic benchmarks, open anatomical templates (FreeSurfer `fsaverage5`), and schematic educational coordinates**.
> - **Strictly non-clinical:** Not intended for medical diagnosis, treatment, or clinical decision-making.
>
> **Public Data & Reference Sources:**
> - Meta FAIR Universal Brain 3D Walkthrough: https://aidemos.atmeta.com/universal-brain/blog/
> - Meta FAIR Universal Brain GitHub (MIT): https://github.com/facebookresearch/universal-brain
> - Meta FAIR Pretrained Weights on Hugging Face (CC BY-NC 4.0): https://huggingface.co/facebook/universal-brain-base
> - FreeSurfer `fsaverage5` open educational cortical surface template

[![License: MIT](https://img.shields.io/badge/License-MIT-2E6F73.svg)](LICENSE)
[![Upstream code: MIT](https://img.shields.io/badge/Upstream_code-MIT-1E3F44.svg)](https://github.com/facebookresearch/universal-brain/blob/main/LICENSE)
[![Upstream weights: CC BY-NC 4.0](https://img.shields.io/badge/Upstream_weights-CC_BY--NC_4.0-9E7D3E.svg)](https://creativecommons.org/licenses/by-nc/4.0/)

**English** · An interactive 3D multi-modality brain-signal and psychology research lab by **Amber Hu**, a personal adaptation and study project built on **Meta FAIR's open-source Universal Brain Model**. It explores how one foundation model reads EEG, MEG, iEEG, fMRI and fNIRS recordings, with a study focus on **emotion, sleep staging and cognitive-load decoding**.

**中文** · **Amber Hu** 的个人改编与开源研习项目：基于 **Meta FAIR 开源 Universal Brain Model** 的可交互 3D 多模态脑信号与心理学研究实验台，探索同一基础模型如何读取 EEG、MEG、iEEG、fMRI 与 fNIRS 五种脑记录，研习重点为**情绪、睡眠分期与认知负荷解码**。

> **Disclaimer · 免责声明** — Strictly educational and academic research. Not a medical device; never for clinical diagnosis, treatment or any medical decision. 仅用于教育与学术研究；非医疗器械，绝不用于临床诊断、治疗或任何医疗决策。

## Attribution · 致谢与来源

All model credit belongs to Meta FAIR and the Universal Brain Model authors (Banville et al., 2026). This repository contains no upstream model code or weights; it provides a bilingual schematic dataset for a Three.js/WebGL 3D lab, reproducible build/validation scripts, and a CPU study-guide wrapper.

模型的全部功劳属于 Meta FAIR 及 Universal Brain Model 作者（Banville et al., 2026）。本仓库不包含上游模型代码或权重，提供的是用于 Three.js/WebGL 3D 实验台的双语示意数据集、可复现的生成/校验脚本，以及 CPU 学习指南脚本。

| Resource | Link |
|:--|:--|
| 3D Walkthrough · 3D 交互导览 | <https://aidemos.atmeta.com/universal-brain/blog/> |
| Upstream repo · 上游仓库 | <https://github.com/facebookresearch/universal-brain> |
| Amber's fork · Amber 的 fork | <https://github.com/Amber-Rabbit/universal-brain> |
| Paper · 论文 | <https://github.com/facebookresearch/universal-brain/blob/main/paper> |
| Weights · 权重 | <https://huggingface.co/facebook/universal-brain-base> |

- Released by Meta FAIR on **December 9, 2026** · Meta FAIR 于 **2026 年 12 月 9 日**发布
- Pretrained on **113,000 hours** of public brain recordings from **35,000+ participants** across **526 studies** · 基于 **526 项研究**、**35,000+ 名参与者**的 **113,000 小时**公开脑记录预训练
- Ranked **#1 across all 5 modalities** on the **74-task** NeuralBench suite vs **60** specialized baselines · 在 **74 项任务**的 NeuralBench 上对阵 **60** 个专用基线模型，**五种模态全部排名第一**

## Modalities · 五种模态

| Modality | Signal · 信号 | Color |
|:--|:--|:--|
| EEG · 脑电图 | Scalp electrical activity, millisecond temporal precision · 头皮电活动，毫秒级时间精度 | `#1E3F44` |
| MEG · 脑磁图 | Magnetic fields from neural currents · 神经电流产生的磁场 | `#B03A2E` |
| iEEG · 颅内脑电图 | Direct cortical and depth electrode recordings · 皮层与深部电极的直接记录 | `#9E7D3E` |
| fMRI · 功能性磁共振成像 | High-resolution whole-brain hemodynamic activity · 高分辨率全脑血流动力学活动 | `#2E6F73` |
| fNIRS · 功能性近红外光谱 | Portable optical blood-oxygenation measurements · 便携式光学血氧测量 | `#C86D44` |

## Verified benchmarks · 已核实基准

| Task · 任务 | Universal Brain Model | Baseline · 基线 |
|:--|--:|--:|
| MEG Neural Text Decoding · MEG 神经文本解码 (character accuracy) | 71% | Brain2Qwerty 63% |
| Single-Trial Visual Decoding, 100 candidates · 单试次视觉解码（100 个候选）(top-1) | 15.9% | Random 1.0% |
| Full-Night Sleep Staging · 整夜睡眠分期 (agreement with sleep specialists) | 79% | — |
| Unseen-Patient Seizure Detection · 未见患者癫痫发作检测 (research benchmark) | 82% | Dedicated baselines 63% |

Figures are transcribed from Meta FAIR's release as summarised in the study notes; see the paper for full evaluation details. 数据转录自 Meta FAIR 发布内容的研习笔记，完整评估细节请参阅论文。

## Checkpoints · 模型检查点

| Checkpoint | Parameters | Best use · 适用场景 |
|:--|--:|:--|
| `xtiny` | 1.6M | Fast local prototyping, CPU testing, Colab tutorials · 快速本地原型、CPU 测试、Colab 教程 |
| `tiny` | 5.3M | Lightweight feature extraction on standard laptops · 普通笔记本上的轻量特征提取 |
| `small` | 21M | Balanced accuracy and speed for fine-tuning · 微调时准确率与速度的平衡 |
| `base` | 85M | Full benchmark performance across all five modalities · 五种模态完整基准性能 |

All four run on a standard laptop CPU or Google Colab without a GPU cluster. 四个检查点均可在普通笔记本 CPU 或 Google Colab 上运行，无需 GPU 集群。

## Repository layout · 目录结构

```
data/koi-neural-explorer.json   bilingual dataset for the 3D lab · 3D 实验台双语数据集
scripts/build_dataset.py       reproducible dataset generator · 可复现数据生成脚本
scripts/validate_dataset.py    strict schema / bounds / palette / values validator · 严格校验脚本
scripts/cpu_quickstart_notes.py CPU study-guide wrapper for upstream checkpoints · CPU 学习指南
```

```bash
python scripts/build_dataset.py
python scripts/validate_dataset.py
python scripts/cpu_quickstart_notes.py            # prints the CPU study guide
```

## Dataset schema · 数据集结构

- `metadata` — project title (EN/ZH), upstream credit, release facts, official links, licenses (MIT code / CC BY-NC 4.0 weights), coordinate-system notes, palette, non-clinical disclaimer. · 项目名称、上游署名、发布信息、官方链接、许可证、坐标系说明、配色与非临床声明。
- `modalities[]` — `id`, `name_en`, `name_zh`, `signal_type`, `temporal_scale`, `spatial_scale`, `color`, `psychology_research_focus_en/zh`, and `sensors[]` (12–18 per modality) with `position [x, y, z]`, `hemisphere`, `lobe`, `placement`, `shell_radius`. · 五种模态及各自传感器。
- `cortical_regions[]` — 8 cortical and limbic loci (visual, auditory, motor, language, cognitive control, emotion) with 3D coordinates and qualitative latency-window descriptions. · 8 个皮层与边缘系统位点及时间窗描述。
- `benchmarks[]` — the 4 verified tasks above. · 上述 4 项已核实基准。
- `checkpoints[]` — the 4 released sizes. · 4 个已发布尺寸。

**Coordinates · 坐标**: frame `+x` right, `+y` superior, `+z` anterior, on a bilateral ellipsoid brain shell `rx=1.0, ry=0.82, rz=1.22`. Positions are a **schematic layout for visualisation**, not measured electrode positions or subject-specific anatomy. `shell_radius` 1.0 = on the shell; below 1.0 = depth/subcortical contacts. 坐标为可视化示意布局，并非实测电极位置或个体解剖。

## License · 许可证

This repository: [MIT](LICENSE). Upstream Universal Brain Model code: MIT. Upstream weights: CC BY-NC 4.0 (non-commercial research) and are not redistributed here.

本仓库采用 MIT 许可证。上游代码为 MIT；上游权重为 CC BY-NC 4.0（非商业研究），本仓库不重新分发权重。

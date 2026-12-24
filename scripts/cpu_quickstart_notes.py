#!/usr/bin/env python3
"""Koi Neural Explorer - CPU quickstart study-guide wrapper.

STUDY GUIDE WRAPPER ONLY. This file does not re-implement, vendor or modify Meta
FAIR's Universal Brain Model. It documents how to load the released `xtiny` or
`base` checkpoints on a standard laptop CPU (or a Google Colab CPU runtime) and
extract embeddings, following the official upstream quickstart.

Upstream (all credit to Meta FAIR and collaborators):
  - Code (MIT):        https://github.com/facebookresearch/universal-brain
  - Amber's fork:      https://github.com/Amber-Rabbit/universal-brain
  - Weights (CC BY-NC 4.0, non-commercial research):
                       https://huggingface.co/facebook/universal-brain-base
  - 3D walkthrough:    https://aidemos.atmeta.com/universal-brain/blog/
  - Paper:             https://github.com/facebookresearch/universal-brain/blob/main/paper

Educational and academic research only. Not for clinical diagnosis or medical use.

Usage:
  python scripts/cpu_quickstart_notes.py                 # print the study guide
  python scripts/cpu_quickstart_notes.py --size xtiny --device eeg --run
                                                         # actually run if installed
"""
from __future__ import annotations

import argparse
import importlib.util
import sys

SIZES = ("xtiny", "tiny", "small", "base")
DEVICES = ("eeg", "meg", "ieeg", "fnirs", "fmri")

GUIDE = """
Koi Neural Explorer - CPU study guide for Meta FAIR's Universal Brain Model
========================================================================

1. Install (Python 3.12+, CPU is enough for xtiny; base also runs on a laptop CPU):

     pip install universal-brain

   Weights download from the Hugging Face Hub on first use, no login needed.
   Weights are CC BY-NC 4.0: non-commercial research only.

2. Load a checkpoint on CPU and embed recordings (adapted from the upstream README):

     import mne
     import torch
     from universal_brain import load_encoder, load_processor

     size = "xtiny"      # "xtiny" | "tiny" | "small" | "base"
     device = "eeg"      # "eeg" | "meg" | "ieeg" | "fnirs" | "fmri"

     path = mne.datasets.sample.data_path() / "MEG" / "sample" / "sample_audvis_raw.fif"
     processor = load_processor(size, device=device)
     encoder = load_encoder(size, device=device)

     inputs = processor(path, starts=[0, 8, 16], duration=8)  # three windows
     with torch.no_grad():
         tokens = encoder(**inputs)          # (windows, channels x patches, width)
     embedding = tokens.mean(dim=1)          # one vector per window, e.g. linear probe

   The sample file contains both MEG and EEG channels; set `device` to match the
   channels you study, following the upstream tutorials.

3. Tutorials (open in Colab, CPU runtime):
     tutorials/eeg_meg_decoding.ipynb
     tutorials/ieeg_decoding.ipynb
     tutorials/fmri_decoding.ipynb
     tutorials/fmri_volumetric.ipynb
     tutorials/fnirs_decoding.ipynb

4. Koi Neural Explorer study focus: compare embeddings across emotion,
   sleep-staging and cognitive-load research paradigms, and relate them to the
   schematic 3D modality layouts in data/koi-neural-explorer.json.

Reminder: educational and academic research only; never clinical diagnosis or
medical use.
"""


def run(size: str, device: str) -> int:
    missing = [m for m in ("universal_brain", "torch", "mne") if importlib.util.find_spec(m) is None]
    if missing:
        print(f"Missing packages: {', '.join(missing)}. Install with: pip install universal-brain")
        return 1
    import mne  # type: ignore
    import torch  # type: ignore
    from universal_brain import load_encoder, load_processor  # type: ignore

    path = mne.datasets.sample.data_path() / "MEG" / "sample" / "sample_audvis_raw.fif"
    processor = load_processor(size, device=device)
    encoder = load_encoder(size, device=device)
    inputs = processor(path, starts=[0, 8, 16], duration=8)
    with torch.no_grad():
        tokens = encoder(**inputs)
    embedding = tokens.mean(dim=1)
    print(f"size={size} device={device} tokens={tuple(tokens.shape)} embedding={tuple(embedding.shape)}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Study-guide wrapper for CPU embedding extraction.")
    ap.add_argument("--size", choices=SIZES, default="xtiny")
    ap.add_argument("--device", choices=DEVICES, default="eeg")
    ap.add_argument("--run", action="store_true", help="run the upstream model if it is installed")
    args = ap.parse_args()
    print(GUIDE)
    if args.run:
        return run(args.size, args.device)
    return 0


if __name__ == "__main__":
    sys.exit(main())

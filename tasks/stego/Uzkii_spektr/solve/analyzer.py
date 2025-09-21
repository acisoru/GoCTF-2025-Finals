import cv2
import numpy as np
import os
import matplotlib.pyplot as plt
from dataclasses import dataclass
from typing import Optional, Tuple, List

# ---------- Helpers ----------

def load_gray_image(path: str) -> np.ndarray:
    img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise FileNotFoundError(f"Could not read image: {path}")
    h, w = img.shape
    H = (h // 8) * 8
    W = (w // 8) * 8
    if H != h or W != w:
        img = img[:H, :W]
    return img

def blocks8(img: np.ndarray) -> List[np.ndarray]:
    H, W = img.shape
    out = []
    for i in range(0, H, 8):
        for j in range(0, W, 8):
            out.append(img[i:i+8, j:j+8])
    return out

def dct_coeff_sequence(img: np.ndarray, coord: Tuple[int, int]=(3,3)) -> np.ndarray:
    seq = []
    for blk in blocks8(img):
        d = cv2.dct(np.float32(blk))
        seq.append(float(d[coord]))
    return np.array(seq, dtype=float)

def basic_stats(x: np.ndarray) -> dict:
    x = np.asarray(x, dtype=float)
    n = x.size
    mean = float(np.mean(x))
    std = float(np.std(x, ddof=1)) if n > 1 else float("nan")
    return {
        "n": n,
        "mean": mean,
        "std": std,
    }

# ---------- Main analysis ----------

@dataclass
class AnalysisResult:
    coeffs: dict
    stats: dict

def analyze_image(path: str) -> AnalysisResult:
    img = load_gray_image(path)
    coeffs = {}
    stats = {}
    for u in range(8):
        for v in range(8):
            seq = dct_coeff_sequence(img, (u,v))
            coeffs[(u,v)] = seq
            stats[(u,v)] = basic_stats(seq)
    return AnalysisResult(coeffs=coeffs, stats=stats)

def plot_all_coeff_hists(img: np.ndarray, outpath: str):
    fig, axes = plt.subplots(8, 8, figsize=(20, 20))
    for u in range(8):
        for v in range(8):
            ax = axes[u, v]
            seq = dct_coeff_sequence(img, (u, v))
            bins = max(10, int(np.sqrt(len(seq))))
            ax.hist(seq, bins=bins, density=True, alpha=0.7, color="steelblue")
            ax.set_title(f"({u},{v})", fontsize=8)
            ax.set_xticks([])
            ax.set_yticks([])
    plt.tight_layout()
    plt.savefig(outpath, dpi=200)
    plt.close()

# ---------- Orchestrate ----------

if __name__ == "__main__":
    stego_path = "hidden.jpg"

    if os.path.exists(stego_path):
        img = load_gray_image(stego_path)
        results = analyze_image(stego_path)

        plot_all_coeff_hists(img, "all_dct_hists.png")
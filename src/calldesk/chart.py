"""One picture for the README."""
from __future__ import annotations

from pathlib import Path

NAMES = {"planned": "Planned order, own topic", "busy_own": "Most reviews first, own topic", "busy_script": "Most reviews first, same script", "worst_script": "Lowest score first, same script"}


def draw(s: dict, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    row = s["covered"]["100"]
    keys = list(NAMES)[::-1]
    fig, ax = plt.subplots(figsize=(9, 3.6), dpi=150)
    ax.barh(range(4), [row[k] for k in keys], height=0.6, color=["#2f5bd0" if k == "planned" else "#b8c1d6" for k in keys])
    for i, k in enumerate(keys):
        ax.text(row[k] + 9, i, f"{row[k]:,}", va="center", fontsize=11, color="#14213f")
    ax.set_yticks(range(4), [NAMES[k] for k in keys], fontsize=11, color="#14213f")
    ax.set_title("With 100 calls, the right topic beats the lowest score", loc="left", fontsize=13.5, fontweight="bold", color="#14213f", pad=24)
    ax.text(0, 1.03, "September to December complaints about the topic discussed on the call", transform=ax.transAxes, fontsize=9.5, color="#52607d")
    ax.set_xticks([])
    ax.tick_params(length=0)
    for side in ax.spines.values():
        side.set_visible(False)
    fig.tight_layout()
    fig.savefig(path, facecolor="white")
    plt.close(fig)

"""Draw the script'd risk register as a 5x5 probability-impact heat map (scores at 21 Nov).
Usage: python3 tools/risk_heatmap.py [out.png]  (default deliverables/report/img/risk-heatmap.png)"""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

# ID: (P, I), copied from report section 5.1 / PLAN.md section 7.
RISKS = {"R01": (4, 5), "R02": (3, 4), "R03": (1, 5), "R04": (5, 4), "R05": (3, 4),
         "R06": (4, 4), "R07": (3, 2), "R08": (2, 5), "R09": (3, 3), "R10": (2, 4),
         "R11": (1, 2), "R12": (2, 1), "R13": (1, 4)}
INK, HIGH, MED, LOW = "#1B2A4A", "#f9c9d6", "#fdebc0", "#d6efdc"
def band(score): return HIGH if score >= 15 else MED if score >= 8 else LOW

out = sys.argv[1] if len(sys.argv) > 1 else "deliverables/report/img/risk-heatmap.png"
fig, ax = plt.subplots(figsize=(7.2, 5.6), dpi=200)
for p in range(1, 6):
    for i in range(1, 6):
        ax.add_patch(Rectangle((p - .5, i - .5), 1, 1, fc=band(p * i), ec="white", lw=2))
        ax.text(p + .44, i - .42, str(p * i), ha="right", va="bottom", fontsize=7, color="#777")
for p in range(1, 6):
    for i in range(1, 6):
        ids = sorted(r for r, pi in RISKS.items() if pi == (p, i))
        if ids:
            ax.text(p, i, "\n".join(ids) if len(ids) < 3 else " ".join(ids), ha="center", va="center",
                    fontsize=11, fontweight="bold", color=INK,
                    bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=INK, lw=1))
labels = ["1\nVery low", "2\nLow", "3\nMedium", "4\nHigh", "5\nVery high"]
ax.set_xticks(range(1, 6), labels, fontsize=9, color=INK)
ax.set_yticks(range(1, 6), [l.replace("\n", "  ") for l in labels], fontsize=9, color=INK)
ax.set_xlim(.5, 5.5); ax.set_ylim(.5, 5.5)
ax.set_xlabel("Probability (P)", color=INK, fontsize=11); ax.set_ylabel("Impact (I)", color=INK, fontsize=11)
ax.tick_params(length=0)
for s in ax.spines.values(): s.set_visible(False)
ax.set_title("script'd risk register: probability-impact heat map (scores at 21 Nov)", color=INK, fontsize=11, pad=10)
ax.legend(handles=[Rectangle((0, 0), 1, 1, fc=c, ec="#bbb") for c in (HIGH, MED, LOW)],
          labels=["High (score 15+)", "Medium (8-14)", "Low (7 or less)"],
          loc="upper center", bbox_to_anchor=(.5, -.17), ncol=3, frameon=False, fontsize=9)
fig.tight_layout()
fig.savefig(out, facecolor="white")
print(out)

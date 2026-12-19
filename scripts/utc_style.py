"""UTC visual standards v2.0: Matplotlib."""
from matplotlib import pyplot as plt
from cycler import cycler

COLORS = ["#141414", "#986815", "#416B91", "#174C49", "#A34E49"]
PAPER = "#FAF9F5"
INK = "#141414"

def apply():
    plt.rcParams.update({
        "figure.facecolor": PAPER, "axes.facecolor": PAPER,
        "text.color": INK, "axes.labelcolor": INK,
        "xtick.color": INK, "ytick.color": INK,
        "font.family": "sans-serif",
        "font.sans-serif": ["Inter", "Helvetica", "Arial", "DejaVu Sans"],
        "axes.titleweight": "bold",
        "axes.prop_cycle": cycler(color=COLORS),
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.spines.left": False, "axes.grid": True,
        "axes.grid.axis": "y", "axes.axisbelow": True,
        "grid.color": "#DADDD5", "grid.linewidth": 0.7,
        "lines.linewidth": 2.4, "savefig.dpi": 300,
        "savefig.facecolor": PAPER,
    })

def footer(fig, source):
    fig.text(.02, .035, "Fuente: " + source, fontsize=8)
    fig.text(.02, .012, "THE URBAN TRANSPORT CHRONICLES", fontsize=8,
             color=COLORS[0], weight="bold")
    fig.subplots_adjust(bottom=.19)

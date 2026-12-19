"""UTC visual standards v1.0: Matplotlib."""
from matplotlib import pyplot as plt
from cycler import cycler

COLORS = ["#174C49", "#B37C38", "#416B91", "#A34E49", "#82958E"]
PAPER = "#FAF9F5"
INK = "#202D2B"

def apply():
    plt.rcParams.update({
        "figure.facecolor": PAPER, "axes.facecolor": PAPER,
        "text.color": INK, "axes.labelcolor": INK,
        "xtick.color": INK, "ytick.color": INK,
        "font.family": "DejaVu Sans",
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

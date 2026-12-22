"""Run python -m examples.plot_final_results after final_comparison_demo."""

import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # Save the figures without opening five windows.
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.ticker import StrMethodFormatter

RESULTS = Path(__file__).resolve().parents[1] / "results"
OUTPUT = RESULTS / "figures"
CVS = [0.0, 0.15, 0.30, 0.50]
SCENARIOS = ["Moderate", "High", "Asymmetric", "Peak"]
MODELS = ["Webster", "QR-1", "QR-2"]
COLORS = {"Webster": "#364665", "QR-1": "#00796B", "QR-2": "#C34E12"}
STYLES = {"Webster": "s--", "QR-1": "o-", "QR-2": "^:"}

# Each figure has a file name, a title and a vertical axis label.
FIGURES = [
    ("01_tts", "Mean total time spent in queues", "TTS (vehicle-seconds)"),
    ("02_delay", "Mean observed delay per arrival", "Delay (seconds)"),
    ("03_queue", "Mean combined queue length", "Vehicles"),
    ("04_reduction", "Reduction in mean TTS relative to Webster", "Reduction (%)"),
    ("05_risk", "Probability of higher TTS than Webster", "Probability (%)"),
]


def read_summary():
    # One row for each scenario, controller and CV.
    data = {}
    with (RESULTS / "final_summary.csv").open(encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            key = (row["scenario"], row["controller"], float(row["cv"]))
            if key in data:
                raise ValueError(f"Duplicate result for {key}")
            if int(row["runs"]) != 100:
                raise ValueError("Use the final results with 100 runs per scenario and CV.")
            data[key] = row

    for scenario in SCENARIOS:
        for model in MODELS:
            for cv in CVS:
                if (scenario, model, cv) not in data:
                    raise ValueError(f"Missing result for {scenario}, {model}, CV {cv}")
    return data


def values(row, webster, figure):
    # Return the plotted value and, where available, its 95% limits.
    tts = float(row["mean_tts"])
    if figure == "01_tts":
        return tts, float(row["tts_ci_low"]), float(row["tts_ci_high"])
    if figure == "02_delay":
        return float(row["mean_delay_s_per_arrival"]), None, None
    if figure == "03_queue":
        return float(row["mean_queue"]), None, None
    if figure == "04_reduction":
        # Example: 80 instead of 100 gives a 20% reduction.
        baseline = float(webster["mean_tts"])
        return 100 * (baseline - tts) / baseline, None, None

    # Convert the observed risk and its Wilson limits to percentages.
    risk = 100 * float(row["worse_probability"])
    return risk, 100 * float(row["risk_ci_low"]), 100 * float(row["risk_ci_high"])


def draw_panel(ax, data, scenario, figure):
    models = MODELS
    if figure in ("04_reduction", "05_risk"):
        models = ["QR-1", "QR-2"]

    for model in models:
        points = []
        lower = []
        upper = []
        for cv in CVS:
            row = data[scenario, model, cv]
            webster = data[scenario, "Webster", cv]
            value, low, high = values(row, webster, figure)
            points.append(value)
            if low is not None:
                lower.append(value - low)
                upper.append(high - value)

        # Hollow circles keep both symbols visible when the lines overlap.
        color = COLORS[model]
        size = 9 if model == "QR-1" else 5
        ax.plot(CVS, points, STYLES[model], color=color, label=model,
                linewidth=2, markersize=size, markerfacecolor="none",
                markeredgewidth=1.6)
        if lower:
            ax.errorbar(CVS, points, yerr=[lower, upper], fmt="none",
                        color=color, capsize=3, linewidth=1.2)

    if figure == "04_reduction":
        ax.axhline(0, color="#64748B", linewidth=1, linestyle="--")
    if figure == "05_risk":
        # Keep zero and 100% visible, even in the high-demand panel.
        if ax.get_ylim()[1] > 18:
            ax.set_ylim(-4, 104)
            ax.set_yticks(range(0, 101, 25))
        else:
            ax.set_ylim(-0.7, 18)
            ax.set_yticks(range(0, 19, 3))

    title = "Time-varying (peak)" if scenario == "Peak" else scenario
    ax.set_title(title, loc="left", fontweight="bold", fontsize=12)
    ax.set_xticks(CVS, ["0.00", "0.15", "0.30", "0.50"])
    ax.set_xlim(-0.025, 0.525)
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,g}"))
    ax.grid(axis="y", color="#DBE2EA")
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["bottom", "left"]].set_color("#94A3B8")


def main():
    data = read_summary()
    OUTPUT.mkdir(exist_ok=True)
    notes = {
        "01_tts": "Bars show approximate 95% confidence intervals for mean TTS.",
        "02_delay": "Each arrival contributes waiting time up to departure or the end of the hour.",
        "03_queue": "Total waiting time divided by 3,600 seconds, across both approaches.",
        "04_reduction": "Positive values favor QR. Negative values favor Webster.",
        "05_risk": "Bars show 95% Wilson intervals. Overlapping symbols indicate equal estimates.",
    }
    with PdfPages(OUTPUT / "traffic_signal_figures.pdf") as pdf:
        for figure, title, unit in FIGURES:
            fig, axes = plt.subplots(2, 2, figsize=(11, 8))
            fig.subplots_adjust(left=0.12, right=0.97, top=0.83, bottom=0.17,
                                wspace=0.28, hspace=0.40)
            for ax, scenario in zip(axes.flat, SCENARIOS):
                draw_panel(ax, data, scenario, figure)

            fig.suptitle(title, fontsize=17, fontweight="bold", y=0.975)
            handles, labels = axes[0, 0].get_legend_handles_labels()
            fig.legend(handles, labels, loc="upper center", ncol=3,
                       bbox_to_anchor=(0.5, 0.94), frameon=False)
            fig.supylabel(unit, x=0.016, fontsize=12)
            fig.supxlabel("Discharge-headway coefficient of variation (CV)", y=0.092, fontsize=12)
            fig.text(0.5, 0.057, notes[figure], ha="center", fontsize=10)
            fig.text(0.5, 0.026, "100 matched runs per CV and scenario. Vertical scales vary by panel.",
                     ha="center", color="#475569", fontsize=10)
            fig.savefig(OUTPUT / (figure + ".png"), dpi=300)
            pdf.savefig(fig)
            plt.close(fig)
            print("Saved", figure + ".png")
    print("Saved all five figures in", OUTPUT)


if __name__ == "__main__":
    main()

from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter

# Paths
BASE_DIR = Path(__file__).resolve().parent
FIGURES_DIR = BASE_DIR / "figures"
FIGURES_DIR.mkdir(exist_ok=True)

# Load experimental results
revision = pd.read_csv(
    BASE_DIR / "revision_comparison.csv"
).set_index("metric")

strategy = pd.read_csv(
    BASE_DIR / "strategy_comparison.csv"
)

# TripSync colour palette
BLUEBERRY = "#A5B4DB"
BLUEBERRY_DARK = "#7585B5"
BLUSH = "#F3DDE8"
PINK = "#DBA9BD"
INK = "#454D68"
MUTED = "#6B7280"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "axes.titlesize": 15,
    "axes.titleweight": "bold",
    "axes.labelcolor": INK,
    "axes.titlecolor": INK,
    "xtick.color": INK,
    "ytick.color": INK,
    "text.color": INK,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.spines.left": False,
    "axes.spines.bottom": False,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "legend.frameon": False,
    "axes.axisbelow": True,
})

STRATEGY_LABELS = [
    "Balanced",
    "Budget-focused",
    "Must-visit-focused"
]

def save_figure(fig, filename):
    fig.tight_layout()

    output_path = FIGURES_DIR / filename

    fig.savefig(
        output_path,
        dpi=300,
        bbox_inches="tight",
        facecolor="white"
    )

    plt.close(fig)
    print(f"Saved: {output_path.name}")


def grouped_bar_chart(
    labels,
    series,
    title,
    ylabel,
    filename,
    ymax=None,
    decimals=2
):
    fig, ax = plt.subplots(figsize=(10, 5.5))

    x = np.arange(len(labels))
    width = 0.75 / len(series)

    for i, (name, values, color) in enumerate(series):
        offset = (i - (len(series) - 1) / 2) * width

        bars = ax.bar(
            x + offset,
            values,
            width=width,
            label=name,
            color=color
        )

        ax.bar_label(
            bars,
            fmt=f"%.{decimals}f",
            padding=4,
            fontsize=10,
            color=INK
        )

    ax.set_title(title, pad=20)
    ax.set_ylabel(ylabel)
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.grid(axis="y", alpha=0.2)

    ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.12),
        ncol=len(series)
    )

    if ymax is not None:
        ax.set_ylim(0, ymax)
    else:
        max_value = max(
            max(values) for _, values, _ in series
        )
        ax.set_ylim(0, max_value * 1.2)

    save_figure(fig, filename)


def revision_chart(
    metrics,
    labels,
    title,
    ylabel,
    filename,
    ymax=None,
    decimals=2
):
    selected = revision.loc[metrics]

    grouped_bar_chart(
        labels=labels,
        series=[
            (
                "Before revision",
                selected["before_revision"].tolist(),
                BLUEBERRY
            ),
            (
                "After revision",
                selected["after_revision"].tolist(),
                PINK
            )
        ],
        title=title,
        ylabel=ylabel,
        filename=filename,
        ymax=ymax,
        decimals=decimals
    )
    
# Figure 1 — Constraint compliance
revision_chart(
    metrics=[
        "valid_alternative_rate",
        "budget_compliance_rate"
    ],
    labels=[
        "Valid alternatives",
        "Budget compliance"
    ],
    title="Constraint Compliance Before and After Revision",
    ylabel="Rate (%)",
    filename="01_constraint_compliance.png",
    ymax=115
)

# Figure 2 — Validation issues
revision_chart(
    metrics=[
        "validation_errors",
        "validation_warnings"
    ],
    labels=["Errors", "Warnings"],
    title="Validation Issues Before and After Revision",
    ylabel="Number of issues",
    filename="02_validation_issues.png",
    decimals=0
)

# Figure 3 — Preference evaluation
revision_chart(
    metrics=[
        "average_satisfaction",
        "average_fairness",
        "average_must_visit_fulfillment"
    ],
    labels=[
        "Satisfaction",
        "Fairness",
        "Must-visit fulfillment"
    ],
    title="Preference Evaluation Before and After Revision",
    ylabel="Score / Rate (%)",
    filename="03_revision_tradeoffs.png",
    ymax=115
)

# Ensure consistent strategy ordering
strategy = strategy.set_index("strategy").loc[
    [
        "balanced",
        "budget_focused",
        "must_visit_focused"
    ]
]

# Figure 4 — Estimated cost
fig, ax = plt.subplots(figsize=(9, 5.5))

bars = ax.bar(
    STRATEGY_LABELS,
    strategy["cost_per_person"],
    color=[BLUEBERRY, BLUSH, BLUEBERRY_DARK],
    width=0.55
)

ax.bar_label(
    bars,
    labels=[
        f"{cost:,.0f}"
        for cost in strategy["cost_per_person"]
    ],
    padding=5,
    color=INK
)

ax.set_title("Estimated Cost by Itinerary Strategy", pad=20)
ax.set_ylabel("Cost per person (KRW)")
ax.set_ylim(0, 115000)
ax.yaxis.set_major_formatter(
    StrMethodFormatter("{x:,.0f}")
)
ax.grid(axis="y", alpha=0.2)

save_figure(fig, "04_strategy_cost.png")


# Figure 5 — Strategy performance
grouped_bar_chart(
    labels=STRATEGY_LABELS,
    series=[
        (
            "Satisfaction",
            strategy["average_satisfaction"].tolist(),
            BLUEBERRY
        ),
        (
            "Fairness",
            strategy["fairness_score"].tolist(),
            BLUEBERRY_DARK
        ),
        (
            "Must-visit fulfillment",
            strategy["must_visit_fulfillment"].tolist(),
            PINK
        )
    ],
    title="Performance Comparison by Itinerary Strategy",
    ylabel="Score / Rate (%)",
    filename="05_strategy_performance.png",
    ymax=115
)


# Figure 6 — Individual satisfaction
grouped_bar_chart(
    labels=STRATEGY_LABELS,
    series=[
        (
            "Member A",
            strategy["member_a_satisfaction"].tolist(),
            BLUEBERRY
        ),
        (
            "Member B",
            strategy["member_b_satisfaction"].tolist(),
            PINK
        )
    ],
    title="Individual Satisfaction by Itinerary Strategy",
    ylabel="Satisfaction score",
    filename="06_individual_satisfaction.png",
    ymax=115
)

print("\nAll evaluation figures generated successfully!")
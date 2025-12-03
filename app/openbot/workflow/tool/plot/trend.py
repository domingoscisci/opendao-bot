from config import PLOT_FOLDER, PLOT_API_ENDPOINT
import os
import matplotlib
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

matplotlib.use("Agg")  # Use non-GUI backend suitable for scripts and servers


def plot_trend(df, indicator) -> str:
    """
    Creates and saves a line chart of the indicator aggregated by year, with a
    trend line.

    Args:
        df (pd.DataFrame): DataFrame with columns 'year', 'nbhd', 'nbhd_label',
        indicator.
        indicator (str): Name of the indicator column to plot.
    """
    # Aggregate by year
    agg = df.groupby("year")[indicator].sum().reset_index()
    agg = agg.sort_values("year")

    # Aesthetic settings
    sns.set_theme(style="whitegrid")
    plt.figure(figsize=(10, 6))

    # Main line
    sns.lineplot(
        data=agg,
        x="year",
        y=indicator,
        marker="o",
        linewidth=2.5,
        color="#0072B2",
        label="Annual value",
    )

    # Trend line (1st degree polynomial regression)
    z = np.polyfit(agg["year"], agg[indicator], 1)
    p = np.poly1d(z)
    plt.plot(
        agg["year"],
        p(agg["year"]),
        "--",
        color="#D55E00",
        linewidth=2,
        label="Trend",
    )

    # Graphic improvements
    plt.title(
        f"Trend of '{indicator}' by year",
        fontsize=18,
        fontweight="bold",
        pad=20,
    )
    plt.xlabel("Year", fontsize=14)
    plt.ylabel(indicator, fontsize=14)
    plt.xticks(agg["year"], rotation=45)
    plt.legend(fontsize=12)
    plt.tight_layout()
    sns.despine()

    # Save figure
    os.makedirs(PLOT_FOLDER, exist_ok=True)
    output_path = os.path.join(PLOT_FOLDER, f"plot_trend_{indicator}.svg")
    plt.savefig(output_path, dpi=150, bbox_inches="tight")

    # Return the API path to the saved figure
    return f"{PLOT_API_ENDPOINT}{os.path.basename(output_path)}"

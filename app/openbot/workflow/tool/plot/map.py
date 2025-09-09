from config import PLOT_FOLDER, PLOT_API_ENDPOINT
import pandas as pd
import geopandas as gpd
import matplotlib
import matplotlib.pyplot as plt
import matplotlib.patheffects as patheffects
import seaborn as sns
import os
from matplotlib.colors import Normalize

matplotlib.use("Agg")  # Use non-GUI backend suitable for scripts and servers


GEOJSON_PATH = "workflow/tool/plot/_assets/milan_neighborhoods.geojson"


def plot_map(
    df,
    indicator,
    geojson_path=GEOJSON_PATH,
    code_col="nbhd_code",
    geojson_code="ID_NIL",
    label_col="nbhd_label",
):
    """
    Create and save a single PNG image with the maps for the first and last year
    of a given indicator, side by side, with a shared colorbar on the left.

    Parameters:
        df: pandas DataFrame with columns year, nbhd_code, nbhd_label, and
        indicators.
        indicator: name of the indicator column to plot.
        geojson_path: path to the neighborhoods geojson file.
        code_col: name of the neighborhood code column in df.
        geojson_code: name of the neighborhood code property in geojson.
        label_col: name of the neighborhood label column in df.
    """
    # Load geographic data
    gdf = gpd.read_file(geojson_path)
    # Ensure codes are strings for merging
    gdf[geojson_code] = gdf[geojson_code].astype(str)
    df[code_col] = df[code_col].astype(str)

    # Find relevant years
    years = sorted(df["year"].unique())
    if len(years) < 2:
        selected_years = years
    else:
        selected_years = [years[0], years[-1]]

    # Style and palette
    sns.set(style="white", font_scale=1.1)
    # Use a more beautiful color palette
    cmap = plt.get_cmap("plasma")

    # Compute global min/max for color scale
    vmin = df[indicator].min()
    vmax = df[indicator].max()

    import matplotlib.gridspec as gridspec

    n_maps = len(selected_years)
    fig = plt.figure(figsize=(6 + 6 * n_maps, 8))
    # Make colorbar thinner by reducing width_ratios
    gs = gridspec.GridSpec(
        1, n_maps + 1, width_ratios=[0.06] + [1] * n_maps, wspace=0.15
    )

    # Colorbar axis (leftmost)
    cax = fig.add_subplot(gs[0, 0])
    # Center the indicator name above the colorbar
    cax.set_title(
        indicator.replace("_", " ").capitalize(),
        fontsize=16,
        weight="bold",
        pad=18,
        loc="center",
    )

    # Map axes
    axes = [fig.add_subplot(gs[0, i + 1]) for i in range(n_maps)]

    for i, year in enumerate(selected_years):
        ax = axes[i]
        df_year = df[df["year"] == year]
        merged = gdf.merge(
            df_year, left_on=geojson_code, right_on=code_col, how="left"
        )
        merged.plot(
            column=indicator,
            cmap=cmap,
            linewidth=0.8,
            ax=ax,
            edgecolor="0.8",
            vmin=vmin,
            vmax=vmax,
            legend=False,
        )
        # Year as title above each map
        ax.set_title(f"Year: {year}", fontsize=18, weight="bold", pad=15)
        ax.axis("off")
        # Neighborhood labels (optional)
        for idx, row in merged.iterrows():
            if row["geometry"] is not None and not pd.isna(row[label_col]):
                x, y = row["geometry"].centroid.x, row["geometry"].centroid.y
                ax.text(
                    x,
                    y,
                    str(row[label_col]),
                    fontsize=7,
                    ha="center",
                    va="center",
                    color="white",
                    weight="bold",
                    alpha=0.7,
                    path_effects=[
                        patheffects.withStroke(linewidth=2, foreground="black")
                    ],
                )

    # Elegant colorbar (vertical, left)
    from matplotlib import colorbar

    norm = Normalize(vmin=vmin, vmax=vmax)
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=norm)
    sm.set_array([])
    cb = colorbar.ColorbarBase(
        cax,
        cmap=cmap,
        norm=norm,
        orientation="vertical",
        extend="both",
        ticks=[vmin, (vmin + vmax) / 2, vmax],
        drawedges=False,
    )

    cb.ax.tick_params(labelsize=12, width=0, length=0)
    # Hide colorbar outline (spine)
    if "outline" in cb.ax.spines:
        cb.ax.spines["outline"].set_visible(False)

    # Set bold tick labels and remove decimals if not needed
    def fmt_tick(val):
        if abs(val - int(val)) < 1e-6:
            return f"{int(val)}"
        else:
            return f"{val:.2f}"

    ticklabels = [fmt_tick(v) for v in [vmin, (vmin + vmax) / 2, vmax]]
    for label, txt in zip(cb.ax.get_yticklabels(), ticklabels):
        label.set_fontweight("bold")
        label.set_text(txt)
    cb.ax.set_yticklabels(ticklabels)

    # Use subplots_adjust instead of tight_layout for GridSpec with colorbar
    fig.subplots_adjust(
        left=0.08, right=0.98, top=0.92, bottom=0.08, wspace=0.18
    )

    # Save figure
    os.makedirs(PLOT_FOLDER, exist_ok=True)
    output_path = os.path.join(PLOT_FOLDER, f"plot_map_{indicator}.png")
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()

    # Return the API path to the saved figure
    return f"{PLOT_API_ENDPOINT}{os.path.basename(output_path)}"

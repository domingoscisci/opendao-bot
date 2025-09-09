from pydantic import BaseModel, Field, field_validator
from typing import List, Dict, Optional, Any
import pandas as pd
import numpy as np
from datetime import datetime


# BasicDescriptiveStats Model --------------------------------------------------
class AreaRef(BaseModel):
    nbhd_code: Any
    nbhd_label: str


class ExtremaValue(BaseModel):
    value: Optional[float] = None
    areas: List[AreaRef] = Field(default_factory=list)
    years: List[int] = Field(default_factory=list)

    @field_validator("years", mode="before")
    @classmethod
    def _years_to_ints(cls, v):
        if v is None:
            return []
        return [int(x) for x in v]


class YearExtrema(BaseModel):
    max: ExtremaValue
    min: ExtremaValue


class BasicStats(BaseModel):
    count: int
    sum: float
    mean: Optional[float]
    median: Optional[float]
    min: Optional[float]
    max: Optional[float]
    std: Optional[float]
    p25: Optional[float]
    p75: Optional[float]


class Meta(BaseModel):
    indicator_id: str
    indicator_label: Optional[str] = None
    unit: str
    level: str
    generated_at: str  # ISO-8601
    dataset_version: Optional[str] = None


class Scope(BaseModel):
    years: List[int]
    n_areas: int
    n_rows: int

    @field_validator("years", mode="before")
    @classmethod
    def _years_to_ints(cls, v):
        return [int(x) for x in v]


class Quality(BaseModel):
    missing_count: int
    missing_by_year: Dict[str, int] = Field(default_factory=dict)
    zero_count: int
    zero_by_year: Dict[str, int] = Field(default_factory=dict)
    duplicates: bool
    notes: Optional[str] = None


class BasicDescriptiveStats(BaseModel):
    meta: Meta
    scope: Scope
    quality: Quality
    overall_stats: BasicStats
    by_year_stats: Dict[str, BasicStats]
    extrema_overall: Dict[str, ExtremaValue]
    extrema_by_year: Dict[str, YearExtrema]


# Main Function ----------------------------------------------------------------
def compute_basic_descriptive_stats(
    df: pd.DataFrame,
    indicator_id: str,
    *,
    indicator_label: Optional[str] = None,
    unit: str = "people",
    level: str = "neighborhood",
    dataset_version: Optional[str] = None,
) -> BasicDescriptiveStats:
    """
    Computes basic descriptive statistics for the 'indicator_id' column.

    Parameters:
        df: DataFrame with at least ['year','nbhd_code','nbhd_label',
            indicator_id]
        indicator_id: name of the indicator column (e.g. 'males')
        indicator_label: human-readable label for the indicator (optional)
        unit: unit of measurement (default: 'people')
        level: territorial level (default: 'neighborhood')
        dataset_version: dataset version (optional)

    Returns:
        Pydantic instance 'BasicDescriptiveStats'
    """
    # TODO: reasoning on hardcoded variables here
    required = {"year", "nbhd_code", "nbhd_label", indicator_id}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    work = df[["year", "nbhd_code", "nbhd_label", indicator_id]].copy()
    work = work.rename(columns={indicator_id: "value"})

    # Scope
    years_sorted = sorted(
        int(y) for y in work["year"].dropna().unique().tolist()
    )
    n_rows = int(len(work))
    n_areas = int(work["nbhd_code"].nunique())

    # Quality
    missing_mask = work["value"].isna()
    zero_mask = work["value"].eq(0)

    missing_by_year = (
        work.assign(year=work["year"].astype(int))
        .groupby("year")["value"]
        .apply(lambda s: int(s.isna().sum()))
        .to_dict()
    )
    zero_by_year = (
        work.assign(year=work["year"].astype(int))
        .groupby("year")["value"]
        .apply(lambda s: int(s.eq(0).sum()))
        .to_dict()
    )
    # Duplicates in (year, nbhd_code)
    duplicates = bool(work.duplicated(subset=["year", "nbhd_code"]).any())
    notes = None

    # Overall and by year statistics
    overall_stats = _describe_series(work["value"])
    by_year_stats: Dict[str, BasicStats] = {
        str(int(y)): _describe_series(g["value"])
        for y, g in work.groupby(work["year"].astype(int))
    }

    # Extremes
    extrema_overall = _extrema(work, "value")
    extrema_year = _extrema_by_year(work, "value")

    model = BasicDescriptiveStats(
        meta=Meta(
            indicator_id=indicator_id,
            indicator_label=indicator_label,
            unit=unit,
            level=level,
            generated_at=datetime.now().isoformat() + "Z",
            dataset_version=dataset_version,
        ),
        scope=Scope(
            years=years_sorted,
            n_areas=n_areas,
            n_rows=n_rows,
        ),
        quality=Quality(
            missing_count=int(missing_mask.sum()),
            missing_by_year={
                str(k): int(v) for k, v in missing_by_year.items()
            },
            zero_count=int(zero_mask.sum()),
            zero_by_year={str(k): int(v) for k, v in zero_by_year.items()},
            duplicates=duplicates,
            notes=notes,
        ),
        overall_stats=overall_stats,
        by_year_stats=by_year_stats,
        extrema_overall=extrema_overall,
        extrema_by_year=extrema_year,
    )
    return model


# Helpers ----------------------------------------------------------------------
def _nanpercentile_safe(arr: np.ndarray, q: float) -> Optional[float]:
    """Percentile ignoring NaN; None if array is empty or all NaN."""
    arr = np.asarray(arr, dtype=float)
    arr = arr[~np.isnan(arr)]
    if arr.size == 0:
        return None
    return float(np.percentile(arr, q))


def _describe_series(x: pd.Series) -> BasicStats:
    """Basic statistics on a numeric Series (ignores NaN)."""
    arr = x.to_numpy(dtype=float)
    mask = ~np.isnan(arr)
    cnt = int(mask.sum())
    ssum = float(np.nansum(arr))
    mean = float(np.nanmean(arr)) if cnt > 0 else None
    median = float(np.nanmedian(arr)) if cnt > 0 else None
    vmin = float(np.nanmin(arr)) if cnt > 0 else None
    vmax = float(np.nanmax(arr)) if cnt > 0 else None
    # sample std (ddof=1) if cnt > 1, otherwise None
    std = float(np.nanstd(arr, ddof=1)) if cnt > 1 else None
    p25 = _nanpercentile_safe(arr, 25)
    p75 = _nanpercentile_safe(arr, 75)
    return BasicStats(
        count=cnt,
        sum=ssum,
        mean=mean,
        median=median,
        min=vmin,
        max=vmax,
        std=std,
        p25=p25,
        p75=p75,
    )


def _extrema(df: pd.DataFrame, value_col: str) -> Dict[str, ExtremaValue]:
    """Overall min and max with areas and years (handles ties)."""
    s_valid = df[value_col].dropna()
    if s_valid.empty:
        return {"max": ExtremaValue(), "min": ExtremaValue()}

    vmax = float(s_valid.max())
    vmin = float(s_valid.min())

    max_rows = df.loc[
        df[value_col] == vmax, ["nbhd_code", "nbhd_label", "year"]
    ]
    min_rows = df.loc[
        df[value_col] == vmin, ["nbhd_code", "nbhd_label", "year"]
    ]

    max_areas = (
        max_rows[["nbhd_code", "nbhd_label"]]
        .drop_duplicates()
        .to_dict("records")
    )
    min_areas = (
        min_rows[["nbhd_code", "nbhd_label"]]
        .drop_duplicates()
        .to_dict("records")
    )

    # Ensure keys are str type for AreaRef
    max_areas = [{str(k): v for k, v in a.items()} for a in max_areas]
    min_areas = [{str(k): v for k, v in a.items()} for a in min_areas]

    max_years = sorted(set(int(y) for y in max_rows["year"].tolist()))
    min_years = sorted(set(int(y) for y in min_rows["year"].tolist()))

    return {
        "max": ExtremaValue(
            value=vmax, areas=[AreaRef(**a) for a in max_areas], years=max_years
        ),
        "min": ExtremaValue(
            value=vmin, areas=[AreaRef(**a) for a in min_areas], years=min_years
        ),
    }


def _extrema_by_year(
    df: pd.DataFrame, value_col: str
) -> Dict[str, YearExtrema]:
    """Min and max for each year (handles ties)."""
    out: Dict[str, YearExtrema] = {}
    for year, g in df.groupby("year"):
        s = g[value_col].dropna()
        if s.empty:
            out[str(int(year))] = YearExtrema(  # type: ignore
                max=ExtremaValue(), min=ExtremaValue()
            )
            continue

        vmax = float(s.max())
        vmin = float(s.min())

        max_rows = g.loc[
            g[value_col] == vmax, ["nbhd_code", "nbhd_label"]
        ].drop_duplicates()
        min_rows = g.loc[
            g[value_col] == vmin, ["nbhd_code", "nbhd_label"]
        ].drop_duplicates()

        out[str(int(year))] = YearExtrema(  # type: ignore
            max=ExtremaValue(
                value=vmax,
                areas=[
                    AreaRef(**{str(k): v for k, v in r.items()})
                    for r in max_rows.to_dict("records")
                ],
                years=[],
            ),
            min=ExtremaValue(
                value=vmin,
                areas=[
                    AreaRef(**{str(k): v for k, v in r.items()})
                    for r in min_rows.to_dict("records")
                ],
                years=[],
            ),
        )
    return out

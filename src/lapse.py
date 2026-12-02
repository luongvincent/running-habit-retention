"""Landmark lapse outcome, same definition as notebook 01 so notebook 02 can rebuild it for any k."""
import pandas as pd

BASE_END, END = 7, 51  # baseline weeks 0..7, lapse onsets counted in weeks 8..51


def inactive_streaks(panel: pd.DataFrame) -> pd.DataFrame:
    d = panel.sort_values(["athlete", "week"])
    run_id = (d.active != d.groupby("athlete").active.shift()).cumsum()
    return d[~d.active].groupby(run_id[~d.active]).agg(
        athlete=("athlete", "first"), start=("week", "min"), length=("week", "size"))


def landmark_outcome(panel: pd.DataFrame, k: int) -> pd.DataFrame:
    """One row per eligible athlete: event=1 if a >=k-week inactive streak starts in weeks 8..51.

    duration_wks counts weeks since the landmark (1..44 for events, 45 if censored).
    Excludes athletes with no run in weeks 0..7 and those already in a >=k streak at week 8.
    """
    s = inactive_streaks(panel)
    lapsing = s[(s.start <= BASE_END + 1) & (s.start + s.length - 1 >= BASE_END + 1) & (s.length >= k)].athlete
    active_in_base = panel[(panel.week <= BASE_END) & panel.active].athlete.unique()
    lapses = s[(s.length >= k) & (s.start >= BASE_END + 1)]
    onset = lapses.groupby("athlete").start.min().reindex(panel.athlete.unique())
    out = pd.DataFrame({
        "event": (onset <= END).astype(int),
        "duration_wks": onset.where(onset <= END, END + 1) - BASE_END,
    })
    out.index.name = "athlete"
    return out[out.index.isin(active_in_base) & ~out.index.isin(lapsing)]

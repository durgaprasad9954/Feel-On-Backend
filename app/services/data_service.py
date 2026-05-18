import pandas as pd
import os
from typing import Optional

DATA_PATH = os.path.join(os.path.dirname(__file__), "../../data/telugu_songs.csv")


def load_data() -> pd.DataFrame:
    raw = pd.read_csv(DATA_PATH)
    str_cols = ["song", "album", "primary_artists", "singers", "starring",
                "music", "label", "image", "media_url", "perma_url",
                "lyrics_snippet", "release_date", "mood"]
    bool_map = {"true": True, "false": False}
    updates = {col: raw[col].fillna("").astype(str) for col in str_cols}
    updates["language"] = raw["language"].fillna("telugu").astype(str)
    updates["play_count"] = pd.to_numeric(raw["play_count"], errors="coerce").fillna(0).astype(int)
    updates["duration"] = pd.to_numeric(raw["duration"], errors="coerce").fillna(0).astype(int)
    updates["year"] = pd.to_numeric(raw["year"], errors="coerce").fillna(0).astype(int)
    for col in ["has_lyrics", "is_320kbps", "explicit_content"]:
        updates[col] = raw[col].astype(str).str.lower().map(bool_map).fillna(False)
    return raw.assign(**updates)


def row_to_dict(row) -> dict:
    return {
        "id": int(row["id"]),
        "song": row["song"],
        "album": row["album"] or None,
        "year": int(row["year"]) if row["year"] else None,
        "music": row["music"] or None,
        "primary_artists": row["primary_artists"] or None,
        "singers": row["singers"] or None,
        "starring": row["starring"] or None,
        "image": row["image"] or None,
        "label": row["label"] or None,
        "language": row["language"] or None,
        "play_count": int(row["play_count"]) if row["play_count"] else None,
        "duration": int(row["duration"]) if row["duration"] else None,
        "has_lyrics": bool(row["has_lyrics"]),
        "media_url": row["media_url"] or None,
        "perma_url": row["perma_url"] or None,
        "release_date": row["release_date"] or None,
        "lyrics_snippet": row["lyrics_snippet"] or None,
        "is_320kbps": bool(row["is_320kbps"]),
        "explicit_content": bool(row["explicit_content"]),
    }


# Singleton in-memory dataframe
_df: Optional[pd.DataFrame] = None


def get_df() -> pd.DataFrame:
    global _df
    if _df is None:
        _df = load_data()
    return _df
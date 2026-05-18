from fastapi import APIRouter, HTTPException, Query
from app.services.data_service import get_df, row_to_dict

router = APIRouter(prefix="/artists", tags=["Artists"])


def _explode_artists(df):
    """Explode comma-separated artists into individual rows."""
    rows = []
    for _, row in df.iterrows():
        artists = [a.strip() for a in str(row["primary_artists"]).split(",") if a.strip()]
        for artist in artists:
            rows.append({"artist": artist, "row": row})
    return rows


@router.get("/")
def get_all_artists(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    df = get_df()
    artist_rows = _explode_artists(df)
    from collections import defaultdict
    artist_map = defaultdict(lambda: {"song_count": 0, "play_count": 0, "image": ""})
    for item in artist_rows:
        a = item["artist"]
        artist_map[a]["song_count"] += 1
        artist_map[a]["play_count"] += int(item["row"]["play_count"] or 0)
        if not artist_map[a]["image"]:
            artist_map[a]["image"] = item["row"]["image"]

    artists_list = [
        {"name": k, **v} for k, v in sorted(artist_map.items(), key=lambda x: -x[1]["play_count"])
    ]
    total = len(artists_list)
    start = (page - 1) * page_size
    end = start + page_size
    return {"total": total, "page": page, "page_size": page_size, "results": artists_list[start:end]}


@router.get("/{artist_name}/songs")
def get_artist_songs(artist_name: str):
    df = get_df()
    q = artist_name.lower()
    mask = (
        df["primary_artists"].str.lower().str.contains(q, na=False) |
        df["singers"].str.lower().str.contains(q, na=False) |
        df["music"].str.lower().str.contains(q, na=False)
    )
    result = df[mask]
    if result.empty:
        raise HTTPException(status_code=404, detail="Artist not found")
    songs = [row_to_dict(row) for _, row in result.iterrows()]
    return {
        "artist": artist_name,
        "song_count": len(songs),
        "songs": songs,
    }
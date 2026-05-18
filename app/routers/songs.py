from fastapi import APIRouter, HTTPException, Query
from typing import Optional
import asyncio, subprocess, time
from app.services.data_service import get_df, row_to_dict

router = APIRouter(prefix="/songs", tags=["Songs"])

# ── YouTube stream URL cache ──────────────────────────────────────────────────
# Maps song_id → (url, fetched_at_timestamp)
# YouTube audio URLs are valid for ~6 hours; we cache for 4h to be safe.
_stream_cache: dict = {}
_CACHE_TTL = 14_400  # 4 hours in seconds


async def _fetch_yt_url(query: str) -> str:
    """Run yt-dlp in a thread pool and return the best-audio stream URL."""
    loop = asyncio.get_event_loop()
    proc = await loop.run_in_executor(None, lambda: subprocess.run(
        [
            "python3", "-m", "yt_dlp",
            "-f", "bestaudio[ext=m4a]/bestaudio",
            "--get-url",
            "--no-playlist",
            f"ytsearch1:{query}",
        ],
        capture_output=True, text=True, timeout=40,
    ))
    urls = [l.strip() for l in proc.stdout.splitlines() if l.strip().startswith("http")]
    if not urls:
        raise RuntimeError(f"yt-dlp found no URL for: {query!r}")
    return urls[0]


@router.get("/")
def get_all_songs(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    sort_by: Optional[str] = Query("play_count", enum=["play_count", "year", "song", "duration"]),
    order: Optional[str] = Query("desc", enum=["asc", "desc"]),
):
    df = get_df()
    ascending = order == "asc"
    df_sorted = df.sort_values(by=sort_by, ascending=ascending)
    total = len(df_sorted)
    start = (page - 1) * page_size
    end = start + page_size
    results = [row_to_dict(row) for _, row in df_sorted.iloc[start:end].iterrows()]
    return {"total": total, "page": page, "page_size": page_size, "results": results}


@router.get("/trending")
def get_trending_songs(limit: int = Query(10, ge=1, le=50)):
    df = get_df()
    top = df.nlargest(limit, "play_count")
    return [row_to_dict(row) for _, row in top.iterrows()]


@router.get("/new-releases")
def get_new_releases(limit: int = Query(10, ge=1, le=50)):
    df = get_df()
    df_valid = df[df["year"] > 0]
    recent = df_valid.sort_values(by=["year", "release_date"], ascending=False).head(limit)
    return [row_to_dict(row) for _, row in recent.iterrows()]


VALID_MOODS = {"calm", "energised", "melancholy", "happy", "focus", "sleepy"}

@router.get("/mood/{mood_id}")
def get_songs_by_mood(
    mood_id: str,
    limit: int = Query(20, ge=1, le=50),
):
    if mood_id.lower() not in VALID_MOODS:
        raise HTTPException(status_code=400, detail=f"Invalid mood. Valid: {', '.join(sorted(VALID_MOODS))}")
    df = get_df()
    mask = df["mood"].str.lower().str.contains(mood_id.lower(), na=False)
    result = df[mask].sort_values("play_count", ascending=False).head(limit)
    if result.empty:
        result = df.sort_values("play_count", ascending=False).head(limit)
    return [row_to_dict(row) for _, row in result.iterrows()]


@router.get("/{song_id}/stream-url")
async def get_stream_url(song_id: int):
    """Return a full-length YouTube audio stream URL for a song (cached 4 h)."""
    df = get_df()
    row = df[df["id"] == song_id]
    if row.empty:
        raise HTTPException(status_code=404, detail="Song not found")

    now = time.time()
    cached = _stream_cache.get(song_id)
    if cached and (now - cached[1]) < _CACHE_TTL:
        return {"url": cached[0], "cached": True}

    song = row.iloc[0]
    query = f"{song['song']} {song['primary_artists']} Telugu full song audio"
    try:
        url = await _fetch_yt_url(query)
    except Exception as exc:
        raise HTTPException(status_code=503, detail=str(exc))

    _stream_cache[song_id] = (url, now)
    return {"url": url, "cached": False}


@router.get("/{song_id}")
def get_song_by_id(song_id: int):
    df = get_df()
    result = df[df["id"] == song_id]
    if result.empty:
        raise HTTPException(status_code=404, detail="Song not found")
    return row_to_dict(result.iloc[0])
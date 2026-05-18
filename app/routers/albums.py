from fastapi import APIRouter, HTTPException, Query
from app.services.data_service import get_df, row_to_dict

router = APIRouter(prefix="/albums", tags=["Albums"])


@router.get("/")
def get_all_albums(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    df = get_df()
    albums_df = (
        df.groupby("album")
        .agg(
            song_count=("id", "count"),
            year=("year", "max"),
            image=("image", "first"),
            label=("label", "first"),
            primary_artists=("primary_artists", "first"),
            play_count=("play_count", "sum"),
        )
        .reset_index()
        .sort_values("play_count", ascending=False)
    )
    total = len(albums_df)
    start = (page - 1) * page_size
    end = start + page_size
    results = albums_df.iloc[start:end].to_dict(orient="records")
    return {"total": total, "page": page, "page_size": page_size, "results": results}


@router.get("/{album_name}/songs")
def get_album_songs(album_name: str):
    df = get_df()
    result = df[df["album"].str.lower() == album_name.lower()]
    if result.empty:
        raise HTTPException(status_code=404, detail="Album not found")
    songs = [row_to_dict(row) for _, row in result.iterrows()]
    return {
        "album": album_name,
        "song_count": len(songs),
        "songs": songs,
    }
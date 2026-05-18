from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from app.services.data_service import get_df, row_to_dict
import uuid

router = APIRouter(prefix="/playlists", tags=["Playlists"])

# In-memory playlist store (replace with a DB in production)
_playlists: dict = {}


class PlaylistCreate(BaseModel):
    name: str
    description: Optional[str] = None


class PlaylistAddSong(BaseModel):
    song_id: int


@router.get("/")
def get_all_playlists():
    return list(_playlists.values())


@router.post("/", status_code=201)
def create_playlist(payload: PlaylistCreate):
    pid = str(uuid.uuid4())
    playlist = {
        "id": pid,
        "name": payload.name,
        "description": payload.description,
        "song_ids": [],
        "songs": [],
    }
    _playlists[pid] = playlist
    return playlist


@router.get("/{playlist_id}")
def get_playlist(playlist_id: str):
    if playlist_id not in _playlists:
        raise HTTPException(status_code=404, detail="Playlist not found")
    pl = _playlists[playlist_id]
    df = get_df()
    songs = []
    for sid in pl["song_ids"]:
        row = df[df["id"] == sid]
        if not row.empty:
            songs.append(row_to_dict(row.iloc[0]))
    return {**pl, "songs": songs}


@router.post("/{playlist_id}/songs", status_code=201)
def add_song_to_playlist(playlist_id: str, payload: PlaylistAddSong):
    if playlist_id not in _playlists:
        raise HTTPException(status_code=404, detail="Playlist not found")
    df = get_df()
    row = df[df["id"] == payload.song_id]
    if row.empty:
        raise HTTPException(status_code=404, detail="Song not found")
    pl = _playlists[playlist_id]
    if payload.song_id not in pl["song_ids"]:
        pl["song_ids"].append(payload.song_id)
    return {"message": "Song added", "playlist_id": playlist_id, "song_id": payload.song_id}


@router.delete("/{playlist_id}/songs/{song_id}")
def remove_song_from_playlist(playlist_id: str, song_id: int):
    if playlist_id not in _playlists:
        raise HTTPException(status_code=404, detail="Playlist not found")
    pl = _playlists[playlist_id]
    if song_id in pl["song_ids"]:
        pl["song_ids"].remove(song_id)
    return {"message": "Song removed"}


@router.delete("/{playlist_id}")
def delete_playlist(playlist_id: str):
    if playlist_id not in _playlists:
        raise HTTPException(status_code=404, detail="Playlist not found")
    del _playlists[playlist_id]
    return {"message": "Playlist deleted"}
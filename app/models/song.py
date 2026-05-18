from pydantic import BaseModel
from typing import Optional, List


class Song(BaseModel):
    id: int
    song: str
    album: Optional[str] = None
    year: Optional[int] = None
    music: Optional[str] = None
    primary_artists: Optional[str] = None
    singers: Optional[str] = None
    starring: Optional[str] = None
    image: Optional[str] = None
    label: Optional[str] = None
    language: Optional[str] = None
    play_count: Optional[int] = None
    duration: Optional[int] = None
    has_lyrics: Optional[bool] = None
    media_url: Optional[str] = None
    perma_url: Optional[str] = None
    release_date: Optional[str] = None
    lyrics_snippet: Optional[str] = None
    is_320kbps: Optional[bool] = None
    explicit_content: Optional[bool] = None


class SongList(BaseModel):
    total: int
    page: int
    page_size: int
    results: List[Song]


class SearchResponse(BaseModel):
    query: str
    total: int
    results: List[Song]
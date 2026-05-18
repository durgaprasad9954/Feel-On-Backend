from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import songs, search, albums, artists, playlists
from app.services.data_service import get_df


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: pre-load CSV into memory
    df = get_df()
    print(f"✅ Loaded {len(df)} songs into memory")
    yield
    # Shutdown (nothing to clean up for in-memory data)


app = FastAPI(
    title="Telugu Music API",
    description="Backend API for Telugu Music App powered by JioSaavn dataset (22960 songs)",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# CORS — allow frontend at localhost:3000
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(songs.router)
app.include_router(search.router)
app.include_router(albums.router)
app.include_router(artists.router)
app.include_router(playlists.router)


@app.get("/", tags=["Health"])
def root():
    df = get_df()
    return {
        "message": "Telugu Music API is running 🎵",
        "total_songs": len(df),
        "docs": "/docs",
    }


@app.get("/stats", tags=["Health"])
def stats():
    df = get_df()
    return {
        "total_songs": len(df),
        "total_albums": df["album"].nunique(),
        "total_artists": df["primary_artists"].str.split(",").explode().str.strip().nunique(),
        "total_labels": df["label"].nunique(),
        "year_range": {
            "min": int(df[df["year"] > 0]["year"].min()),
            "max": int(df[df["year"] > 0]["year"].max()),
        },
        "most_played": df.nlargest(1, "play_count")[["id", "song", "play_count"]].to_dict(orient="records")[0],
    }
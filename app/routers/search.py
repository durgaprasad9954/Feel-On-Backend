from fastapi import APIRouter, Query
from fuzzywuzzy import fuzz
from app.services.data_service import get_df, row_to_dict

router = APIRouter(prefix="/search", tags=["Search"])


@router.get("/")
def search(
    q: str = Query(..., min_length=1, description="Search query"),
    limit: int = Query(20, ge=1, le=100),
    fuzzy: bool = Query(False, description="Enable fuzzy search"),
):
    df = get_df()
    q_lower = q.lower().strip()

    if fuzzy:
        def score(row):
            fields = f"{row['song']} {row['primary_artists']} {row['album']} {row['singers']}".lower()
            return fuzz.partial_ratio(q_lower, fields)
        df = df.copy()
        df["_score"] = df.apply(score, axis=1)
        results_df = df[df["_score"] >= 60].sort_values("_score", ascending=False).head(limit)
    else:
        mask = (
            df["song"].str.lower().str.contains(q_lower, na=False) |
            df["primary_artists"].str.lower().str.contains(q_lower, na=False) |
            df["album"].str.lower().str.contains(q_lower, na=False) |
            df["singers"].str.lower().str.contains(q_lower, na=False) |
            df["starring"].str.lower().str.contains(q_lower, na=False) |
            df["music"].str.lower().str.contains(q_lower, na=False)
        )
        results_df = df[mask].head(limit)

    results = [row_to_dict(row) for _, row in results_df.iterrows()]
    return {"query": q, "total": len(results), "results": results}
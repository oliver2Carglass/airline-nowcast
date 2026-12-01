from fastapi import FastAPI

app = FastAPI(
    title="airline-nowcast",
    description="Nowcasting of airline earnings surprises.",
    version="0.1.0",
)


@app.get("/health", tags=["monitoring"])
def health() -> dict[str, str]:
    """Indique que l'API est en vie (utilisé plus tard par Kubernetes)."""
    return {"status": "ok"}

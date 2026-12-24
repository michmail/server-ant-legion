from fastapi import FastAPI

app = FastAPI(
    title="Ant Legion Helper API",
    description="Backend API for Ant Legion Helper.",
    version="0.1.0",
)


@app.get("/health", tags=["system"])
async def health() -> dict[str, str]:
    """Return a lightweight service health status."""
    return {"status": "ok", "service": "ant-legion-server"}

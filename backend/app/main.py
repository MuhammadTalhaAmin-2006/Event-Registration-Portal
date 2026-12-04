from fastapi import FastAPI
from app.routers.health import router as health_router

app = FastAPI(
    title="Event Registration Portal",
    description="Backend API for the Event Registration Portal",
    version="1.0.0"
)

# Register API routes
app.include_router(
    health_router,
    prefix="/api/v1",
    tags=["Health"]
)


@app.get("/")
def home():
    return {
        "message": "Event Registration Portal API is running!"
    }
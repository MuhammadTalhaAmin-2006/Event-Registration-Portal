
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.routers.health import router as health_router
from app.routers.whoami import router as whoami_router
from app.routers.auth import router as auth_router

app = FastAPI(
    title="Event Registration Portal",
    description="Backend API for the Event Registration Portal",
    version="1.0.0"
)


# Convert validation errors from HTTP 422 to HTTP 400
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
):
    return JSONResponse(
        status_code=400,
        content={
            "success": False,
            "message": "Invalid request data",
            "errors": exc.errors()
        }
    )


# Register API routes
app.include_router(
    health_router,
    prefix="/api/v1",
    tags=["Health"]
)

app.include_router(
    whoami_router,
    prefix="/api/v1",
    tags=["Network"]
)

app.include_router(
    auth_router,
    prefix="/api/v1/auth",
    tags=["Authentication"]
)


@app.get("/")
def home():
    return {
        "message": "Event Registration Portal API is running!"
    }

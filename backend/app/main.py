
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.routers.health import router as health_router
from app.routers.whoami import router as whoami_router
from app.routers.auth import router as auth_router
from app.routers.events import router as events_router
from app.routers.registrations import router as registrations_router
from fastapi.middleware.cors import CORSMiddleware
app = FastAPI(
    title="Event Registration Portal",
    description="Backend API for the Event Registration Portal",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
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

app.include_router(
    events_router,
    prefix="/api/v1/events",
    tags=["Events"]
)

app.include_router(
    registrations_router,
    prefix="/api/v1/registrations",
    tags=["Registrations"]
)


@app.get("/")
def home():
    return {
        "message": "Event Registration Portal API is running!"
    }

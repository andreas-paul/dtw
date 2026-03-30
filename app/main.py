from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import compare, stream

app = FastAPI(title="SedimentDTW API", version="0.1.0")

# TODO: Check if CORSMiddleware error is resolved with new ty or fastapi versions
# TODO: Restrict CORS for deployment
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(compare.router)
app.include_router(stream.router)

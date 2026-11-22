from fastapi import APIRouter
from .endpoints import upload, convert, jobs, preview, styles, compress, download, history, auth

api_router = APIRouter()

api_router.include_router(upload.router, tags=["upload"])
api_router.include_router(convert.router, tags=["convert"])
api_router.include_router(jobs.router, tags=["jobs"])
api_router.include_router(preview.router, tags=["preview"])
api_router.include_router(styles.router, tags=["styles"])
api_router.include_router(compress.router, tags=["compress"])
api_router.include_router(download.router, tags=["download"])
api_router.include_router(history.router, tags=["history"])
api_router.include_router(auth.router, tags=["auth"])

from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from starlette.responses import FileResponse, PlainTextResponse

from app.analytics import track_page_view
from app.config import get_settings
from app.db import init_db
from app.routers import admin, admin_content, api, auth, pages, payments

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.add_middleware(
    SessionMiddleware,
    secret_key=settings.secret_key,
    https_only=settings.base_url.startswith("https://"),
)
app.mount("/static", StaticFiles(directory="app/static"), name="static")


@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    # Served directly (not a redirect) — some browsers cache a redirect's
    # target oddly for this literal path, and .ico is the most universally
    # recognized format for it regardless of SVG favicon support.
    return FileResponse("app/static/img/favicon.ico", media_type="image/x-icon")


@app.get("/google062ef2a75928b6c7.html", include_in_schema=False)
def google_site_verification():
    return PlainTextResponse(
        "google-site-verification: google062ef2a75928b6c7.html",
        media_type="text/html",
    )
    
       
@app.get("/robots.txt", include_in_schema=False)
def robots_txt():
    return PlainTextResponse(
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /admin\n"
        "Disallow: /account/\n"
        "Disallow: /api/\n"
        "Sitemap: https://japan-travel-kbic-924m.onrender.com/sitemap.xml\n"
    )
    

@app.get("/sitemap.xml", include_in_schema=False)
def sitemap_xml():
    base = "https://japan-travel-kbic-924m.onrender.com"
    paths = ["/", "/explore", "/itineraries", "/guides/beginner", "/news"]
    urls = "".join(f"<url><loc>{base}{p}</loc></url>" for p in paths)
    return PlainTextResponse(
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        f"{urls}</urlset>",
        media_type="application/xml",
    )
    

app.include_router(pages.router, dependencies=[Depends(track_page_view)])
app.include_router(auth.router)
app.include_router(api.router)
app.include_router(payments.router)
app.include_router(admin.router)
app.include_router(admin_content.router)

import logging
import secrets
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError

from .api import library, stories
from .config import get_settings
from .errors import AppError, CostConfirm
from .logs import setup
from .services import jobs, seed

setup()
log = logging.getLogger("vse")


@asynccontextmanager
async def lifespan(app: FastAPI):
    get_settings().media_dir.mkdir(parents=True, exist_ok=True)
    seed.run()
    jobs.recover()
    yield


app = FastAPI(title="Viral Story Engine", version="1.0.0", lifespan=lifespan)
app.include_router(stories.router)
app.include_router(library.router)


def problem(status: int, message: str, hint: str = "", **extra) -> JSONResponse:
    return JSONResponse({"message": message, "hint": hint, **extra}, status)


@app.middleware("http")
async def guard(request: Request, call_next):
    token = get_settings().app_api_token
    if token and request.url.path != "/api/health" and not secrets.compare_digest(request.headers.get("authorization", "").encode(), f"Bearer {token}".encode()):
        return problem(401, "Kein Zugriff.", "APP_API_TOKEN stimmt nicht überein.")
    return await call_next(request)


@app.exception_handler(AppError)
async def app_error(_: Request, e: AppError):
    return problem(e.status, e.message, e.hint, **({"cost": e.cost} if isinstance(e, CostConfirm) else {}))


@app.exception_handler(RequestValidationError)
async def invalid(_: Request, e: RequestValidationError):
    first = e.errors()[0]
    return problem(422, "Eine Eingabe ist ungültig.", f"{'.'.join(str(x) for x in first['loc'][1:])}: {first['msg']}")


@app.exception_handler(OperationalError)
async def database(_: Request, e: OperationalError):
    log.error("Datenbankfehler: %s", e)
    return problem(503, "Die Datenbank ist nicht erreichbar.", "Läuft PostgreSQL? Siehe README, Abschnitt Fehlerhilfe.")


@app.exception_handler(Exception)
async def crash(request: Request, e: Exception):
    log.exception("Unerwarteter Fehler bei %s", request.url.path)
    return problem(500, "Ein unerwarteter Fehler ist aufgetreten.", "Details stehen im Protokoll des Servers.")

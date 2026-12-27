"""The web API."""

from functools import lru_cache
from typing import Annotated

from fastapi import Depends, FastAPI, Response, status
from pydantic import BaseModel

from ruleproof import database
from ruleproof.settings import Settings

app = FastAPI(title="RuleProof")


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]  # values come from the environment


class Health(BaseModel):
    api: bool
    database: bool


@app.get("/api/health")
def health(settings: Annotated[Settings, Depends(get_settings)], response: Response) -> Health:
    """Say which parts are working. Returns 503 if the database is not."""
    database_ok = database.is_reachable(settings.database_url)
    if not database_ok:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return Health(api=True, database=database_ok)

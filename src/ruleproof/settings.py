"""Settings, read from environment variables."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # No default: starting without a database address should fail loudly.
    database_url: str

import os
from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

# Temporary config. Day 20 replaces this with pydantic-settings.
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://docqa:docqa_dev_password@localhost:5433/docqa",
)

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def get_db() -> Generator[Session, None, None]:
    with SessionLocal() as db:
        yield db

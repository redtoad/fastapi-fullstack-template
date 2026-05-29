from typing import Generator, Annotated

from fastapi.params import Depends
from sqlmodel import Session

from core.db import engine


def get_db() -> Generator[Session, None, None]:
    """Get a database connection."""
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_db)]

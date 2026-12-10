"""SQLite 연결과 DB 세션."""
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DB_PATH = Path(__file__).parent / "database.db"

# check_same_thread=False: FastAPI가 요청을 다른 스레드에서 처리해도 SQLite를 쓸 수 있게 한다.
engine = create_engine(f"sqlite:///{DB_PATH}", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    """모든 모델의 부모 클래스."""


def get_db():
    """요청 하나마다 세션을 열고, 끝나면 닫는다. 라우터에서 Depends로 받아 쓴다."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

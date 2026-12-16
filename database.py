"""SQLite 연결과 DB 세션."""
import os
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DB_PATH = Path(__file__).parent / "database.db"

# DB를 바꿀 때 고치는 곳은 여기뿐이다. 환경 변수 DATABASE_URL이 없으면 SQLite 파일을 쓴다.
DATABASE_URL = os.environ.get("DATABASE_URL", f"sqlite:///{DB_PATH}")

# check_same_thread=False: FastAPI가 요청을 다른 스레드에서 처리해도 SQLite를 쓸 수 있게 한다.
# 이 선택지는 SQLite 전용이라 다른 DB에는 넘기지 않는다.
options = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=options)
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

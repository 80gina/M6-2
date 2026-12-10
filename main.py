"""영드림스터디카페 스터디룸 관리 앱. 실행: uvicorn main:app --reload"""
from fastapi import FastAPI

from database import Base, engine
from routers.room_router import router

Base.metadata.create_all(engine)  # 표가 없으면 만든다

app = FastAPI(title="영드림스터디카페 스터디룸 관리")
app.include_router(router)

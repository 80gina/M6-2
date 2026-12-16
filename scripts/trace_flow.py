"""요청 하나가 지나갈 때의 세션 열기·닫기, 실행되는 SQL, 응답을 보여 준다.

임시 DB 파일을 쓰므로 database.db는 바뀌지 않는다. 실행: python scripts/trace_flow.py
"""
import logging
import os
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
TEMP = Path(tempfile.mkdtemp())
os.environ["DATABASE_URL"] = f"sqlite:///{(TEMP / 'trace.db').as_posix()}"

import uvicorn
from sqlalchemy import event

import database
from main import app
from services import room_service

PORT = 8765
log = []


@event.listens_for(database.engine, "before_cursor_execute")
def on_sql(conn, cursor, statement, parameters, context, executemany):
    log.append(f"  SQL  {' '.join(statement.split())}  {parameters}")


def traced_db():
    """get_db가 하는 일을 기록한다."""
    log.append("  세션 열기 (get_db)")
    for db in database.get_db():
        yield db
    log.append("  세션 닫기")


app.dependency_overrides[database.get_db] = traced_db


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


opener = urllib.request.build_opener(NoRedirect)


def request(method, path, form=None):
    log.clear()
    body = urllib.parse.urlencode(form).encode() if form is not None else None
    try:
        response = opener.open(urllib.request.Request(f"http://127.0.0.1:{PORT}{path}", body, method=method))
    except urllib.error.HTTPError as error:
        response = error
    text = response.read().decode()
    time.sleep(0.2)  # 세션을 닫는 기록이 남을 때까지
    print(f"\n### {method} {path}")
    if form is not None:
        print(f"  보낸 본문: {urllib.parse.unquote_plus(body.decode())}")
    for line in log:
        print(line)
    location = response.headers.get("Location")
    print(f"  응답 {response.status}" + (f"  Location: {location}" if location else ""))
    return text


def main():
    logging.disable(logging.CRITICAL)
    server = uvicorn.Server(uvicorn.Config(app, port=PORT, log_level="critical"))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    while not server.started:
        time.sleep(0.05)

    room = {"name": "4인실 B", "capacity": "4", "hourly_price": "5000", "description": "예시"}
    request("POST", "/rooms/new", room)
    for _ in range(2):
        request("GET", "/rooms/1")
    request("GET", "/rooms")
    request("POST", "/rooms/1/edit", {**room, "capacity": "8"})
    html = request("POST", "/rooms/new", {**room, "name": "", "capacity": "여섯"})
    print("  화면의 안내:", [line.strip() for line in html.splitlines() if line.strip().startswith("<li>")])
    request("POST", "/rooms/1/delete")
    html = request("GET", "/rooms/1")
    print("  화면 제목:", next(line.strip() for line in html.splitlines() if "<h1>" in line))

    print("\n### 서비스는 화면 없이도 쓸 수 있다 (REST로 바꿀 때 그대로 남는 부분)")
    from schemas.room import RoomForm
    with database.SessionLocal() as db:
        room_id, errors = room_service.create_room(db, RoomForm(name="6인실 C", capacity="6", hourly_price="7000"))
        print("  create_room →", room_id, errors)
        print("  JSON:", room_service.get_room(db, room_id).model_dump())

    server.should_exit = True
    thread.join()
    database.engine.dispose()
    (TEMP / "trace.db").unlink()
    TEMP.rmdir()


if __name__ == "__main__":
    main()

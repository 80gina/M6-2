# 영드림스터디카페 스터디룸 관리

스터디룸의 이름, 수용 인원, 시간당 요금, 설명을 등록하고 보고 고치고 지우는 웹 앱입니다.
FastAPI, SQLAlchemy, SQLite, Jinja2로 만들었습니다.

## 🩺 사전평가 지적별 답

평가 항목 18개의 부족한 점·보완을 번호별로 답했습니다: [docs/평가보완.md](docs/평가보완.md)

## 📚 미션 답안

모든 답은 [docs/미션답안.md](docs/미션답안.md)에 모았습니다.

| 질문 | 링크 |
| --- | --- |
| 🛣️ 요청이 흐르는 길 | [답 보기](docs/미션답안.md#g1-요청이-흐르는-길) |
| ↔️ GET과 POST, PRG | [답 보기](docs/미션답안.md#g2-get과-post-그리고-prg) |
| 📝 폼 입력이 처리되는 과정 | [답 보기](docs/미션답안.md#g3-폼-흐름) |
| 🧱 모델과 세션 | [답 보기](docs/미션답안.md#g4-모델과-세션) |
| ⚙️ ORM CRUD의 원리 | [답 보기](docs/미션답안.md#g5-crud-원리) |
| 🗂️ 레이어를 나눈 이유와 문제점 | [답 보기](docs/미션답안.md#q1-레이어-분리의-이유와-문제점) |
| 🔄 DB를 바꾼다면 | [답 보기](docs/미션답안.md#q2-db를-바꾼다면) |
| 🔗 관계를 추가한다면 | [답 보기](docs/미션답안.md#q3-관계를-추가한다면) |
| 🌐 SSR을 REST로 바꾼다면 | [답 보기](docs/미션답안.md#q4-ssr을-rest로-바꾼다면) |
| 🩺 사전평가 보완 | [답 보기](docs/미션답안.md#e-사전평가-보완) |

## 실행 방법 (Windows PowerShell)

Python 3.10 이상이 필요합니다. 이 폴더에서 순서대로 실행합니다.

1. 가상환경 만들기

```powershell
python -m venv .venv
```

2. 패키지 설치

```powershell
.venv\Scripts\python -m pip install -r requirements.txt
```

3. 서버 실행

```powershell
.venv\Scripts\python -m uvicorn main:app --port 8000
```

브라우저에서 http://localhost:8000 을 엽니다. 종료는 `Ctrl+C`입니다.
처음 실행하면 이 폴더에 `database.db` 파일이 생깁니다.

## 저장된 데이터 확인

```powershell
.venv\Scripts\python -c "import sqlite3; print(sqlite3.connect('database.db').execute('SELECT * FROM rooms').fetchall())"
```

## 화면과 주소

| 방식 | 주소 | 하는 일 |
| --- | --- | --- |
| GET | `/` | 홈 |
| GET | `/rooms` | 목록 |
| GET | `/rooms/new` | 등록 폼 |
| POST | `/rooms/new` | 등록 후 상세로 이동(303) |
| GET | `/rooms/{번호}` | 상세 |
| GET | `/rooms/{번호}/edit` | 수정 폼 |
| POST | `/rooms/{번호}/edit` | 수정 후 상세로 이동(303) |
| POST | `/rooms/{번호}/delete` | 삭제 후 목록으로 이동(303) |

홈 화면에는 앱 설명 한 문장, "룸 목록 보기"와 "새 룸 등록" 버튼, 상단 메뉴(홈·룸 목록·새 룸 등록)가 있습니다.

없는 번호를 열면 "해당 데이터를 찾을 수 없습니다" 화면이 나옵니다.

## 구조

```
main.py          앱 시작, 표 만들기
database.py      SQLite 연결, 세션(get_db)
routers/         요청을 받아 화면을 돌려줌
services/        입력값 검사 같은 업무 규칙
repositories/    DB에서 읽고 쓰기
models/          DB 표 모양 (Room)
schemas/         폼 입력과 화면 출력용 객체
templates/       HTML 화면
```

요청 하나는 이렇게 흘러갑니다.

`브라우저 → routers → services → repositories → database.db → templates → 브라우저`

## 모델과 세션

| 모델 `Room` 속성 | 표 `rooms`의 컬럼 |
| --- | --- |
| `id` (primary_key) | 번호, DB가 자동으로 정함 |
| `name` String(30), nullable=False | 룸 이름 |
| `capacity`, `hourly_price` Integer | 인원, 요금 |
| `description` Text, 기본값 "" | 설명 |

세션(`Session`)은 **요청 하나 동안의 작업대**입니다. `get_db`가 열고(`SessionLocal()`), 라우터가 `Depends`로 받고, 응답 뒤 `finally`에서 닫습니다. 객체를 바꾸면 세션이 기억해 두었다가 `commit()` 때 SQL로 보냅니다.

## CRUD가 동작하는 원리

| 동작 | 내 코드 | 실제 실행된 SQL |
| --- | --- | --- |
| 등록 | `repository.add`: `db.add` → `commit` → `refresh` | `INSERT`, 이어서 번호를 다시 읽는 `SELECT` |
| 조회 | `db.get(Room, id)`, `db.scalars(select(Room))` | `SELECT ... WHERE id = ?`, `ORDER BY id` |
| 수정 | `setattr(room, ...)` → `commit` | **바뀐 컬럼만** `UPDATE rooms SET capacity=?` |
| 삭제 | `db.delete(room)` → `commit` | `DELETE FROM rooms WHERE id = ?` |

## 폼 입력의 흐름

| 단계 | 값의 모습 | 코드 |
| --- | --- | --- |
| ① HTML 입력 | `<input name="capacity">` | `templates/form.html` |
| ② 요청 본문 | `name=4인실 B&capacity=4&...` | 브라우저가 POST |
| ③ `Form()` 수신 | 글자(str) | `room_form()` |
| ④ 객체로 묶기 | `RoomForm` (Pydantic) | `schemas/room.py` |
| ⑤ 검사·변환 | `capacity` "4" → 4 | `room_service.validate` |
| ⑥ 저장 | `Room(**values)` | `repository.add` |
| ⑦ 화면 | `RoomView` → Jinja2 | `detail.html` |

`Form()`의 이름은 HTML의 `name`과 같아야 합니다. 숫자 칸도 글자로 받는 이유는 `여섯`을 넣었을 때 FastAPI의 기본 422 오류 대신 **우리말 안내**를 보여 주기 위해서입니다.

## 레이어를 나눈 이유와 문제점

| 한 파일에 섞으면 생기는 문제 | 지금 구조에서는 |
| --- | --- |
| 화면을 고치다 저장 코드를 망가뜨림 | 화면은 `routers`·`templates`, 저장은 `repositories` |
| 같은 검사를 등록·수정에 두 번 씀 | `room_service.validate` 한 곳 |
| 웹을 켜지 않으면 규칙을 시험할 수 없음 | 서비스만 불러 실행 가능 (아래 실행) |
| DB를 바꾸면 모든 주소의 코드를 고침 | `database.py`(연결), `repositories`(조회)만 |

**나눈 구조의 문제점(대가):** 파일과 호출 단계가 늘고, 작은 앱에서는 `list_rooms`처럼 거의 전달만 하는 함수가 생깁니다. 또 지금은 저장소가 `commit()`까지 해서, 두 저장을 한 번에 묶어야 하는 기능(예: 6-3의 예약+결제)이 생기면 `commit` 위치를 서비스로 옮겨야 합니다.

## DB를 바꾼다면

| 바꿀 것 | 내용 |
| --- | --- |
| 연결 주소 | 환경 변수 `DATABASE_URL` (없으면 SQLite) |
| 드라이버 | PostgreSQL이면 예: `psycopg` 설치 필요 (이 과제의 패키지 범위 밖) |
| SQLite 전용 선택지 | `check_same_thread`는 SQLite일 때만 넘김 |
| 동작 차이 | SQLite는 `String(30)` 길이를 막지 않지만 PostgreSQL은 막음 |
| 기존 데이터 | `create_all`은 빈 표만 만들고 데이터를 옮기거나 표를 고치지 않음 → 이전 작업 필요 |
| 그대로인 것 | `models`, `repositories`, `services`, `routers`, `templates` |

▶️ 다른 SQLite 파일로 바꿔 실행하는 것은 `scripts/trace_flow.py`로 확인했습니다. **PostgreSQL·MySQL 연결은 실행하지 않았습니다(미실행).**

```powershell
$env:DATABASE_URL = "sqlite:///other.db"
```

## 관계를 추가한다면

모델 간 관계는 **과제 제약으로 구현하지 않았습니다.** 예약(`Reservation`)을 더한다면 다음 순서입니다. (아래 코드는 설명용이며 **실행하지 않았습니다**.)

```python
class Reservation(Base):
    __tablename__ = "reservations"
    id: Mapped[int] = mapped_column(primary_key=True)
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id"), nullable=False)
    start_at: Mapped[datetime]
    room: Mapped["Room"] = relationship(back_populates="reservations")
```

| 층 | 달라지는 것 |
| --- | --- |
| `models` | 외래 키, `relationship`, `Room.reservations` |
| `database` | SQLite는 `PRAGMA foreign_keys=ON`을 켜야 외래 키를 검사 |
| `repositories` | 예약까지 함께 읽을 때 `selectinload`로 N+1 조회 방지 |
| `services` | 시간 겹침 검사, **예약이 있는 룸의 삭제**를 막을지 정하기 |
| `schemas` | `RoomView`에 예약 목록을 담을지 결정 (세션이 닫힌 뒤 읽으면 오류) |
| `routers`·`templates` | 예약 주소와 화면 |
| 기존 DB | `create_all`은 새 표만 만듦. 기존 표에 컬럼을 더하면 이전 작업 필요 |

## SSR을 REST로 바꾼다면

| 항목 | 지금 (SSR) | REST API로 바꾸면 |
| --- | --- | --- |
| 응답 | HTML | JSON |
| 주소·방식 | GET/POST, `/rooms/1/delete` | GET/POST/PUT/DELETE, `/rooms/1` |
| 상태 코드 | 200, 303, 400, 404 | 200, 201, 204, 404, 422 |
| 입력 | `Form()` 글자 | JSON 본문, 타입이 있는 Pydantic 모델 |
| 중복 방지 | PRG(303) | 리다이렉트 불필요. 화면 쪽에서 중복 전송 방지 |
| 없어지는 것 | | `templates/`, 폼 화면 주소 |
| 바뀌는 것 | | `routers/`, `schemas/` |
| **그대로** | | `services/`, `repositories/`, `models/`, `database.py` |

REST 전환은 **구현하지 않았습니다.** 다만 서비스가 화면 없이 동작하고 결과를 JSON 모양으로 바꿀 수 있는 것은 확인했습니다.

## POST 다음에 리다이렉트하는 이유 (PRG)

저장 요청(POST)의 결과 화면을 바로 보여주면, 새로고침할 때 저장이 한 번 더 일어납니다.
저장한 뒤 303으로 다른 화면(GET)에 보내면, 새로고침해도 화면만 다시 열립니다.

## 이번에 넣지 않은 것

로그인과 모델 간 관계는 과제 제약에 따라 넣지 않았습니다. 다음 미션(6-3)에서 추가합니다.

## 발표 자료

- 발표자료: [docs/발표자료.md](docs/발표자료.md)
- 시연 시나리오: [docs/시연시나리오.md](docs/시연시나리오.md)

# 영드림스터디카페 스터디룸 관리

스터디룸의 이름, 수용 인원, 시간당 요금, 설명을 등록하고 보고 고치고 지우는 웹 앱입니다.
FastAPI, SQLAlchemy, SQLite, Jinja2로 만들었습니다.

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

## POST 다음에 리다이렉트하는 이유 (PRG)

저장 요청(POST)의 결과 화면을 바로 보여주면, 새로고침할 때 저장이 한 번 더 일어납니다.
저장한 뒤 303으로 다른 화면(GET)에 보내면, 새로고침해도 화면만 다시 열립니다.

## 이번에 넣지 않은 것

로그인과 모델 간 관계는 과제 제약에 따라 넣지 않았습니다. 다음 미션(6-3)에서 추가합니다.

## 발표 자료

- 발표자료: [docs/발표자료.md](docs/발표자료.md)
- 시연 시나리오: [docs/시연시나리오.md](docs/시연시나리오.md)

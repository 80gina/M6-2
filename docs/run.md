# 실행 확인 기록

실행 환경: Windows 11, Python 3.14.7. 실행 중인 서버(localhost:8000)에 요청을 보내 상태 코드와 database.db 내용을 확인한 출력 원문입니다.

```text
GET / -> 200
   확인: 화면 열림
GET /rooms -> 200
   확인: 화면 열림
GET /rooms/new -> 200
   확인: 화면 열림
   DB: [(1, 'R-01 소모임룸', 4, 8000)]
POST /rooms/new -> 303  Location: /rooms/2
   확인: 등록 후 303
   DB: [(1, 'R-01 소모임룸', 4, 8000), (2, '시험룸', 4, 8000)]
   확인: DB에 1행 추가
GET /rooms/2 -> 200
   확인: 상세에 전체 필드
GET /rooms/2 -> 200
   DB: [(1, 'R-01 소모임룸', 4, 8000), (2, '시험룸', 4, 8000)]
   확인: 새로고침해도 중복 등록 없음
GET /rooms -> 200
   확인: 목록에 보임
GET /rooms/2/edit -> 200
   확인: 수정 폼에 기존 값
POST /rooms/2/edit -> 303  Location: /rooms/2
   확인: 수정 후 303
   DB: [(1, 'R-01 소모임룸', 4, 8000), (2, '시험룸(수정)', 6, 11000)]
   확인: DB 값 변경
POST /rooms/new -> 400
   확인: 잘못된 입력은 안내 문구
   DB: [(1, 'R-01 소모임룸', 4, 8000), (2, '시험룸(수정)', 6, 11000)]
   확인: 잘못된 입력은 저장 안 됨
POST /rooms/2/delete -> 303  Location: /rooms
   확인: 삭제 후 목록으로 303
   DB: [(1, 'R-01 소모임룸', 4, 8000)]
   확인: DB에서 삭제
GET /rooms/2 -> 404
   확인: 없는 데이터 안내 화면
GET /rooms/9999/edit -> 404
   확인: 없는 데이터 안내 화면
POST /rooms/9999/delete -> 404
   확인: 없는 데이터 안내 화면
모두 통과
```

## DB 파일 위치

서버를 처음 실행하면 저장소 폴더의 `database.db`가 생깁니다(`database.py`의 `DB_PATH`, `.gitignore`로 커밋 제외). `DATABASE_URL`을 주면 그 DB를 씁니다.

## 세션·SQL·응답 기록 (2026-12-16)

`python scripts/trace_flow.py`의 출력입니다. 임시 DB를 사용합니다.

```text
### POST /rooms/new
  보낸 본문: name=4인실 B&capacity=4&hourly_price=5000&description=예시
  세션 열기 (get_db)
  SQL  INSERT INTO rooms (name, capacity, hourly_price, description) VALUES (?, ?, ?, ?)  ('4인실 B', 4, 5000, '예시')
  SQL  SELECT rooms.id, rooms.name, rooms.capacity, rooms.hourly_price, rooms.description FROM rooms WHERE rooms.id = ?  (1,)
  세션 닫기
  응답 303  Location: /rooms/1

### GET /rooms/1
  세션 열기 (get_db)
  SQL  SELECT rooms.id, rooms.name, rooms.capacity, rooms.hourly_price, rooms.description FROM rooms WHERE rooms.id = ?  (1,)
  세션 닫기
  응답 200

### GET /rooms/1
  세션 열기 (get_db)
  SQL  SELECT rooms.id, rooms.name, rooms.capacity, rooms.hourly_price, rooms.description FROM rooms WHERE rooms.id = ?  (1,)
  세션 닫기
  응답 200

### GET /rooms
  세션 열기 (get_db)
  SQL  SELECT rooms.id, rooms.name, rooms.capacity, rooms.hourly_price, rooms.description FROM rooms ORDER BY rooms.id  ()
  세션 닫기
  응답 200

### POST /rooms/1/edit
  보낸 본문: name=4인실 B&capacity=8&hourly_price=5000&description=예시
  세션 열기 (get_db)
  SQL  SELECT rooms.id, rooms.name, rooms.capacity, rooms.hourly_price, rooms.description FROM rooms WHERE rooms.id = ?  (1,)
  SQL  UPDATE rooms SET capacity=? WHERE rooms.id = ?  (8, 1)
  세션 닫기
  응답 303  Location: /rooms/1

### POST /rooms/new
  보낸 본문: name=&capacity=여섯&hourly_price=5000&description=예시
  세션 열기 (get_db)
  세션 닫기
  응답 400
  화면의 안내: ['<li>룸 이름을 입력해 주세요.</li><li>수용 인원은(는) 숫자로 입력해 주세요.</li>']

### POST /rooms/1/delete
  세션 열기 (get_db)
  SQL  SELECT rooms.id, rooms.name, rooms.capacity, rooms.hourly_price, rooms.description FROM rooms WHERE rooms.id = ?  (1,)
  SQL  DELETE FROM rooms WHERE rooms.id = ?  (1,)
  세션 닫기
  응답 303  Location: /rooms

### GET /rooms/1
  세션 열기 (get_db)
  SQL  SELECT rooms.id, rooms.name, rooms.capacity, rooms.hourly_price, rooms.description FROM rooms WHERE rooms.id = ?  (1,)
  세션 닫기
  응답 404
  화면 제목: <h1>해당 데이터를 찾을 수 없습니다</h1>

### 서비스는 화면 없이도 쓸 수 있다 (REST로 바꿀 때 그대로 남는 부분)
  create_room → 1 []
  JSON: {'id': 1, 'name': '6인실 C', 'capacity': 6, 'hourly_price': 7000, 'description': ''}
```

"""업무 규칙 담당. 입력값을 검사하고 저장소를 호출한다."""
from sqlalchemy.orm import Session

from models.room import Room
from repositories import room_repository
from schemas.room import RoomForm, RoomView


def _to_number(text: str, label: str, minimum: int, maximum: int, errors: list[str]) -> int:
    try:
        number = int(text.strip())
    except ValueError:
        errors.append(f"{label}은(는) 숫자로 입력해 주세요.")
        return 0
    if not minimum <= number <= maximum:
        errors.append(f"{label}은(는) {minimum:,} 이상 {maximum:,} 이하로 입력해 주세요.")
    return number


def validate(form: RoomForm) -> tuple[dict, list[str]]:
    """저장할 값과 오류 문구 목록을 돌려준다."""
    errors: list[str] = []
    name = form.name.strip()
    if not name:
        errors.append("룸 이름을 입력해 주세요.")
    elif len(name) > 30:
        errors.append("룸 이름은 30자까지 입력할 수 있습니다.")
    values = {
        "name": name,
        "capacity": _to_number(form.capacity, "수용 인원", 1, 100, errors),
        "hourly_price": _to_number(form.hourly_price, "시간당 요금", 0, 1_000_000, errors),
        "description": form.description.strip(),
    }
    return values, errors


def list_rooms(db: Session) -> list[RoomView]:
    return [RoomView.model_validate(room) for room in room_repository.find_all(db)]


def get_room(db: Session, room_id: int) -> RoomView | None:
    room = room_repository.find_by_id(db, room_id)
    return RoomView.model_validate(room) if room else None


def create_room(db: Session, form: RoomForm) -> tuple[int | None, list[str]]:
    values, errors = validate(form)
    if errors:
        return None, errors
    return room_repository.add(db, Room(**values)).id, []


def update_room(db: Session, room_id: int, form: RoomForm) -> tuple[bool, list[str]]:
    """(룸이 있었는지, 오류 목록)을 돌려준다."""
    room = room_repository.find_by_id(db, room_id)
    if room is None:
        return False, []
    values, errors = validate(form)
    if not errors:
        for key, value in values.items():
            setattr(room, key, value)
        room_repository.save(db)
    return True, errors


def delete_room(db: Session, room_id: int) -> bool:
    room = room_repository.find_by_id(db, room_id)
    if room is None:
        return False
    room_repository.delete(db, room)
    return True

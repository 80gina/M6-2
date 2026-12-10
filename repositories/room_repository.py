"""데이터 접근 담당. DB를 직접 다루는 코드는 여기에만 둔다."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from models.room import Room


def find_all(db: Session) -> list[Room]:
    return list(db.scalars(select(Room).order_by(Room.id)))


def find_by_id(db: Session, room_id: int) -> Room | None:
    return db.get(Room, room_id)


def add(db: Session, room: Room) -> Room:
    db.add(room)
    db.commit()
    db.refresh(room)  # DB가 정해 준 id를 가져온다
    return room


def save(db: Session) -> None:
    """바꾼 값을 DB에 반영한다."""
    db.commit()


def delete(db: Session, room: Room) -> None:
    db.delete(room)
    db.commit()

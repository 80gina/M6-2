"""폼 입력과 화면 출력에 쓰는 객체. DB 모델(Room)을 화면에 직접 넘기지 않는다."""
from pydantic import BaseModel, ConfigDict


class RoomForm(BaseModel):
    """폼에서 받은 글자 그대로. 검사는 서비스에서 한다."""
    name: str = ""
    capacity: str = ""
    hourly_price: str = ""
    description: str = ""


class RoomView(BaseModel):
    """화면에 보여 줄 스터디룸."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    capacity: int
    hourly_price: int
    description: str

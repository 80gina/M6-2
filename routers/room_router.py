"""요청과 응답 담당. 어떤 주소에서 어떤 화면을 보여 줄지 정한다."""
from pathlib import Path

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from database import get_db
from schemas.room import RoomForm
from services import room_service

router = APIRouter()
templates = Jinja2Templates(directory=Path(__file__).parent.parent / "templates")


def room_form(
    name: str = Form(""),
    capacity: str = Form(""),
    hourly_price: str = Form(""),
    description: str = Form(""),
) -> RoomForm:
    """HTML 폼의 값을 Form()으로 받아 RoomForm으로 묶는다."""
    return RoomForm(name=name, capacity=capacity, hourly_price=hourly_price, description=description)


def page(request: Request, name: str, status_code: int = 200, **context):
    return templates.TemplateResponse(request, name, context, status_code=status_code)


def not_found(request: Request):
    return page(request, "not_found.html", status_code=404)


def form_page(request: Request, title: str, action: str, form, errors=(), status_code: int = 200):
    return page(request, "form.html", status_code=status_code,
                title=title, action=action, form=form, errors=errors)


@router.get("/", response_class=HTMLResponse)
def home(request: Request):
    return page(request, "home.html")


@router.get("/rooms", response_class=HTMLResponse)
def room_list(request: Request, db: Session = Depends(get_db)):
    return page(request, "list.html", rooms=room_service.list_rooms(db))


# "/rooms/new"는 "/rooms/{room_id}"보다 먼저 적어야 new가 번호로 해석되지 않는다.
@router.get("/rooms/new", response_class=HTMLResponse)
def new_form(request: Request):
    return form_page(request, "새 스터디룸 등록", "/rooms/new", RoomForm())


@router.post("/rooms/new")
def create(request: Request, form: RoomForm = Depends(room_form), db: Session = Depends(get_db)):
    room_id, errors = room_service.create_room(db, form)
    if errors:
        return form_page(request, "새 스터디룸 등록", "/rooms/new", form, errors, status_code=400)
    return RedirectResponse(f"/rooms/{room_id}", status_code=303)


@router.get("/rooms/{room_id}", response_class=HTMLResponse)
def detail(request: Request, room_id: int, db: Session = Depends(get_db)):
    room = room_service.get_room(db, room_id)
    if room is None:
        return not_found(request)
    return page(request, "detail.html", room=room)


@router.get("/rooms/{room_id}/edit", response_class=HTMLResponse)
def edit_form(request: Request, room_id: int, db: Session = Depends(get_db)):
    room = room_service.get_room(db, room_id)
    if room is None:
        return not_found(request)
    return form_page(request, "스터디룸 수정", f"/rooms/{room_id}/edit", room)


@router.post("/rooms/{room_id}/edit")
def update(request: Request, room_id: int, form: RoomForm = Depends(room_form),
           db: Session = Depends(get_db)):
    found, errors = room_service.update_room(db, room_id, form)
    if not found:
        return not_found(request)
    if errors:
        return form_page(request, "스터디룸 수정", f"/rooms/{room_id}/edit", form, errors, status_code=400)
    return RedirectResponse(f"/rooms/{room_id}", status_code=303)


@router.post("/rooms/{room_id}/delete")
def delete(request: Request, room_id: int, db: Session = Depends(get_db)):
    if not room_service.delete_room(db, room_id):
        return not_found(request)
    return RedirectResponse("/rooms", status_code=303)

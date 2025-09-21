import os
import secrets
from pathlib import Path

import jwt
from fastapi import FastAPI, Request, Response, HTTPException, Depends, UploadFile, File
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import HTMLResponse, RedirectResponse
from starlette.staticfiles import StaticFiles

from db import database, User, Image
from utils import get_hashed_password, verify_password

JWT_SECRET = secrets.token_urlsafe(32)


class Auth(BaseModel):
    username: str
    password: str


class RedirectMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        if response.status_code == 401:
            return RedirectResponse(url='/logout')
        return response


def get_current_user_from_cookie(request: Request, response: Response):
    token = request.cookies.get("session")
    if not token:
        raise HTTPException(status_code=401, detail="Missing JWT token")

    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=['HS256'])
        return payload
    except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
        response.delete_cookie(key="session")
        raise HTTPException(status_code=401, detail="Invalid or expired JWT token")


def create_signed_cookie(data: dict) -> str:
    return jwt.encode(data, JWT_SECRET, algorithm='HS256')


app = FastAPI(
    docs_url=None,
    redoc_url=None,
    openapi_url=None
)

app.add_middleware(RedirectMiddleware)

templates = Jinja2Templates(directory='templates')
app.mount("/static", StaticFiles(directory="static"), name="static")

upload_dir = "static/uploads"
os.makedirs(upload_dir, exist_ok=True)


@app.on_event('startup')
async def startup():
    if not database.is_connected:
        await database.connect()


@app.on_event('shutdown')
async def shutdown():
    if database.is_connected:
        await database.disconnect()


@app.get("/", response_class=HTMLResponse)
async def landing_page(request: Request):
    return templates.TemplateResponse("landing.html", {"request": request})


@app.get("/gallery", response_class=HTMLResponse)
async def gallery_page(request: Request, current_user: dict = Depends(get_current_user_from_cookie)):
    user = await User.objects.get(username=current_user['username'])

    images = await Image.objects.filter(user=user).order_by(Image.upload_date.desc()).all()

    return templates.TemplateResponse(
        "image_gallery.html",
        {
            "request": request,
            "images": images,
            "current_user": current_user
        }
    )


@app.post("/gallery", response_class=HTMLResponse)
async def upload_image(
        request: Request,
        image_file: UploadFile = File(...),
        current_user: dict = Depends(get_current_user_from_cookie)):
    try:
        if not image_file:
            raise HTTPException(status_code=400, detail="Файл не был загружен")

        if not image_file.filename:
            raise HTTPException(status_code=400, detail="Имя файла отсутствует")
        if not image_file.content_type or not image_file.content_type.startswith('image/'):
            raise HTTPException(status_code=400,
                                detail="Файл должен быть изображением. Получен тип: " + str(image_file.content_type))

        content = await image_file.read()
        file_size = len(content)

        if file_size > 10 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="Размер файла не должен превышать 10MB")

        file_extension = os.path.splitext(image_file.filename)[1].lower()
        allowed_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp']
        if file_extension not in allowed_extensions:
            raise HTTPException(status_code=400,
                                detail=f"Неподдерживаемый формат файла. Разрешены: {', '.join(allowed_extensions)}")

        upload_dir = "static/uploads"
        os.makedirs(upload_dir, exist_ok=True)

        user = await User.objects.get(username=current_user['username'])
        image_record = await Image.objects.create(
            filename="",
            original_name=image_file.filename,
            user=user
        )

        file_path = os.path.join(upload_dir, str(image_record.id))
        try:
            with open(file_path, "wb") as buffer:
                buffer.write(content)
            print(f"File saved successfully: {file_path}")
        except Exception as e:
            await image_record.delete()
            raise HTTPException(status_code=500, detail=f"Ошибка сохранения файла: {str(e)}")

        await image_record.update(filename="")
        print(f"Database record created for user: {current_user['username']}")

        return RedirectResponse(url="/gallery", status_code=303)

    except HTTPException:
        raise
    except Exception as e:
        print(f"Unexpected error during file upload: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Внутренняя ошибка сервера: {str(e)}")


@app.delete("/delete-image/{image_id}")
async def delete_image(
        image_id: int,
        current_user: dict = Depends(get_current_user_from_cookie)
):
    user = await User.objects.get(username=current_user['username'])
    image = await Image.objects.get_or_none(id=image_id, user=user)

    if not image:
        raise HTTPException(status_code=404, detail="Изображение не найдено")

    file_path = f"static/uploads/{image_id}"
    if os.path.exists(file_path):
        os.remove(file_path)
    await image.delete()

    return {"message": "Изображение удалено"}


@app.get("/download-image/{full_path:path}")
async def download_image(
        full_path: str,
        current_user: dict = Depends(get_current_user_from_cookie)
):
    image_id = full_path.split("/")[0]
    user = await User.objects.get(username=current_user['username'])

    image = await Image.objects.get_or_none(id=image_id, user=user)
    
    if not image:
        raise HTTPException(status_code=404, detail="Изображение не найдено")

    file_path = Path(f"static/uploads/{full_path}").resolve(strict=False)

    try:
        with open(file_path, "rb") as file:
            content = file.read()
        file_extension = os.path.splitext(image.original_name)[1].lower()
        mime_types = {
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.png': 'image/png',
            '.gif': 'image/gif',
            '.bmp': 'image/bmp',
            '.webp': 'image/webp'
        }
        content_type = mime_types.get(file_extension, 'application/octet-stream')

        from fastapi.responses import Response
        return Response(
            content=content,
            media_type=content_type,
            headers={
                "Content-Disposition": f"attachment; filename=\"{image.original_name}\"",
                "Content-Length": str(len(content))
            }
        )

    except Exception as e:
        print(f"Error reading file {file_path}: {str(e)}")
        raise HTTPException(status_code=500, detail="Ошибка чтения файла")


@app.post('/auth/register')
async def register(response: Response, auth: Auth):
    if await User.objects.get_or_none(username=auth.username) is not None:
        raise HTTPException(status_code=400, detail='Username already registered')
    user = User(username=auth.username, password=get_hashed_password(auth.password))
    await user.save()
    cookie_data = {
        'username': auth.username,
    }
    token = create_signed_cookie(cookie_data)
    response.set_cookie(key="session", value=token, httponly=True, max_age=3600)
    return {"message": "User registered successfully"}


@app.post('/auth/login')
async def login(response: Response, auth: Auth):
    user = await User.objects.get_or_none(username=auth.username)

    if not user or not verify_password(auth.password, user.password):
        raise HTTPException(status_code=404, detail='Incorrect username or password')
    cookie_data = {
        'username': auth.username,
    }
    token = create_signed_cookie(cookie_data)
    response.set_cookie(key="session", value=token, httponly=True, max_age=3600)
    return {"message": "Logged in successfully"}


@app.get('/logout')
async def logout(response: Response):
    response = RedirectResponse(url='/login')
    response.delete_cookie(key="session")
    return response


@app.get('/login', response_class=HTMLResponse)
async def login_form(request: Request):
    return templates.TemplateResponse(request, 'login.html')


@app.get('/register', response_class=HTMLResponse)
async def register_form(request: Request):
    return templates.TemplateResponse(request, 'register.html')

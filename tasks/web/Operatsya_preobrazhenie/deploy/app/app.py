import os
import secrets
import uuid
from pathlib import Path

import re
import jwt
from fastapi import FastAPI, Request, Response, HTTPException, Depends, UploadFile, File
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import HTMLResponse, RedirectResponse
from starlette.staticfiles import StaticFiles
import subprocess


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


@app.on_event('startup')
async def startup():
    os.makedirs('/tmp/uploads', exist_ok=True)


@app.get("/", response_class=HTMLResponse)
async def landing_page(request: Request):
    return templates.TemplateResponse("landing.html", {"request": request})



def convert_image(file_path, output_format):
    
    if output_format == "auto":
        filename = file_path.lower()
        if filename.endswith(('.png', '.gif', '.bmp', '.tiff')):
            output_format = "png"
        else:
            output_format = "jpg"
    
    unique_id = str(uuid.uuid4())
    output_path = f"/tmp/uploads/{unique_id}.{output_format}"
    
    try:
        if output_format == "png":
            cmd = ['convert', file_path, '-quality', '95', output_path]
        else:  # jpg
            cmd = ['convert', file_path, '-quality', '90', '-background', 'white', '-flatten', output_path]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            raise Exception(f"ImageMagick conversion failed: {result.stderr}")
        
        with open(output_path, 'rb') as f:
            data = f.read()
        
        return data, output_path
        
    except Exception as e:
        if os.path.exists(output_path):
            os.unlink(output_path)
        raise e

@app.get("/converter", response_class=HTMLResponse)
async def converter_page(request: Request, current_user: dict = Depends(get_current_user_from_cookie)):
    return templates.TemplateResponse("converter.html", {"request": request})

@app.post("/convert")
async def convert_image_file(request: Request, current_user: dict = Depends(get_current_user_from_cookie)):
    input_file_path = None
    output_file_path = None
    
    try:
        form = await request.form()
        file = form.get("file")
        output_format = form.get("output_format", "auto")
        
        if not file:
            raise HTTPException(status_code=400, detail="No file provided")
        
        filename = file.filename.lower()
        image_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp']
        
        if not any(filename.endswith(ext) for ext in image_extensions):
            raise HTTPException(status_code=400, detail="Unsupported image format")
        
        input_unique_id = str(uuid.uuid4())
        input_file_path = f"/tmp/uploads/{input_unique_id}{os.path.splitext(filename)[1]}"
        
        content = await file.read()
        with open(input_file_path, 'wb') as f:
            f.write(content)
        
        converted_data, output_file_path = convert_image(input_file_path, output_format)
        
        if output_format == "png" or (output_format == "auto" and filename.endswith(('.png', '.gif', '.bmp', '.tiff'))):
            media_type = "image/png"
            extension = ".png"
        else:
            media_type = "image/jpeg"
            extension = ".jpg"
        
        from starlette.responses import Response
        return Response(
            content=converted_data,
            media_type=media_type,
            headers={"Content-Disposition": f"attachment; filename={os.path.splitext(filename)[0]}{extension}"}
        )
                
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Image conversion failed: {str(e)}")
    
    finally:
        if input_file_path and os.path.exists(input_file_path):
            os.unlink(input_file_path)
        if output_file_path and os.path.exists(output_file_path):
            os.unlink(output_file_path)


@app.post('/auth/login')
async def login(response: Response, auth: Auth):
    password_pattern = r'^(?:[ABCDE]{2}[0-9])(?:[FGHIJ]{2}[0-9])(?:[KLMNO]{2}[0-9])(?:[PQRST]{2}[0-9])(?:[UVWXY]{2}[0-9])(?:[ZABCD]{2}[0-9])$'
    
    if auth.username == 'sUp3rG0ADm1n15tr470R' and re.match(password_pattern, auth.password):
        cookie_data = {
            'username': auth.username,
        }
        token = create_signed_cookie(cookie_data)
        response.set_cookie(key="session", value=token, httponly=True, max_age=3600)
        return {"message": "Logged in successfully"}
    else:
        raise HTTPException(status_code=404, detail='Incorrect username or password')


@app.get('/logout')
async def logout(response: Response):
    response = RedirectResponse(url='/login')
    response.delete_cookie(key="session")
    return response


@app.get('/login', response_class=HTMLResponse)
async def login_form(request: Request):
    return templates.TemplateResponse(request, 'login.html')



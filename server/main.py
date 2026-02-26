from fastapi import FastAPI, Response, APIRouter, Depends, HTTPException, File, UploadFile, Form, status
from fastapi.security import OAuth2PasswordBearer 
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel 
from sqlalchemy.orm import Session
from passlib.context import CryptContext
import jwt
import datetime
from typing import Optional, List
import os
import uuid
import shutil
from pathlib import Path

# Импорты из ваших модулей
from bd.connect_db import get_db
from bd.model_users import User
from bd.model_ads import Advertisement, Image

app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8081"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Настройки
pwd_hash = CryptContext(schemes=["argon2"], deprecated="auto")
SECRET_KEY = 'qwe23i32309frf23d02jei0j20wi0o1wiei0jIIPOI()!I@EJ)IJ0i1iwjiqsjd0'
ALGORITHM = 'HS256'
ACCESS_TOKEN_EXPIRE_MINUTES = 15
REFRESH_TOKEN_EXPIRE_DAYS = 7

# Настройки загрузки файлов
UPLOAD_DIRECTORY = Path("uploads/images")
UPLOAD_DIRECTORY.mkdir(parents=True, exist_ok=True)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="user/log_in")

# Модели данных
class UserCreate(BaseModel):
    username: str
    email: str
    password: str
    phone: str = None

class UserLogin(BaseModel):
    username: str
    password: str
    
class RefreshTokenRequest(BaseModel):
    refresh_token: str
    
class AdvertisementBase(BaseModel):
    title: str
    description: str
    connection: str
    price: float
    
class AdvertisementCreate(AdvertisementBase):
    pass

class ImageResponse(BaseModel):
    id: int
    filename: str
    file_path: str
    
    class Config:
        from_attributes = True

class UserResponse(BaseModel):
    id: int
    username: str
    connection: Optional[str] = None
    
    class Config:
        from_attributes = True

class AdvertisementResponse(AdvertisementBase):
    id: int
    user_id: int
    created_at: datetime.datetime
    images: List[str] = []
    author: Optional[UserResponse] = None
    is_owner: bool = False
    
    class Config:
        from_attributes = True

# Вспомогательные функции
def save_upload_file(upload_file: UploadFile, destination: Path) -> str:
    try:
        with destination.open("wb") as buffer:
            shutil.copyfileobj(upload_file.file, buffer)
    finally:
        upload_file.file.close()
    return str(destination)

async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid authentication credentials")
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")
    
    user = db.query(User).filter(User.username == username).first()
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return user

# Добавьте эту функцию в ваш FastAPI код
async def get_optional_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            return None
    except jwt.PyJWTError:
        return None
    
    user = db.query(User).filter(User.username == username).first()
    return user

# Эндпоинты
@app.post("/user/logout")
async def logout_user(response: Response):
    response.delete_cookie(
        key="auth_token",
        path="/",
        domain="localhost",
        secure=False,
        httponly=True,
        samesite="lax"
    )
    return {"message": "Logged out successfully"}

@app.post("/user/reg_in")
async def reg_users(user_data: UserCreate, db: Session = Depends(get_db)):
    try:
        db_user_email = db.query(User).filter(User.email == user_data.email).first()
        if db_user_email:
            raise HTTPException(status_code=400, detail="Email already registered")
        
        db_user_username = db.query(User).filter(User.username == user_data.username).first()
        if db_user_username:
            raise HTTPException(status_code=400, detail="Username already taken")
        
        hash_password = pwd_hash.hash(user_data.password)
        new_user = User(
            username=user_data.username,
            email=user_data.email,
            password_hash=hash_password,
            phone=user_data.phone
        )
        
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        return {"message": "User created successfully"} 
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"Registration error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error during registration")

@app.post("/user/log_in")
async def log_users(user_data: UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.username == user_data.username).first()
    if not db_user:
        raise HTTPException(status_code=400, detail="User not found")
    
    if not pwd_hash.verify(user_data.password, db_user.password_hash):
        raise HTTPException(status_code=400, detail="Incorrect password")
    
    access_token_expires = datetime.datetime.utcnow() + datetime.timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token_data = {"sub": db_user.username, "id": db_user.id, "exp": access_token_expires}
    access_token = jwt.encode(access_token_data, SECRET_KEY, algorithm=ALGORITHM)

    refresh_token_expires = datetime.datetime.utcnow() + datetime.timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    refresh_token_data = {"sub": db_user.username, "id": db_user.id, "exp": refresh_token_expires, "type": "refresh"}
    refresh_token = jwt.encode(refresh_token_data, SECRET_KEY, algorithm=ALGORITHM)
    
    return {
        "token": access_token,
        "refresh_token": refresh_token,
        "username": db_user.username
    }

@app.post("/user/refresh")
async def refresh_token(request: RefreshTokenRequest):
    try:
        payload = jwt.decode(request.refresh_token, SECRET_KEY, algorithms=[ALGORITHM])
        
        if payload.get("type") != "refresh":
            raise HTTPException(status_code=400, detail="invalid token type")
        
        if datetime.datetime.utcnow() > datetime.datetime.fromtimestamp(payload["exp"]):
            raise HTTPException(status_code=400, detail="Refresh token expired")
        
        access_token_expires = datetime.datetime.utcnow() + datetime.timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token_data = {"sub": payload["sub"], "id": payload["id"], "exp": access_token_expires}
        access_token = jwt.encode(access_token_data, SECRET_KEY, algorithm=ALGORITHM)
        
        return {"token": access_token}
    
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=400, detail="Refresh token expired")
    except jwt.PyJWTError:
        raise HTTPException(status_code=400, detail="Invalid refresh token")

@app.post("/advertisements/create", response_model=AdvertisementResponse) 
async def create_advertisement(
    title: str = Form(...),
    description: str = Form(...),
    connection: str = Form(...),
    price: float = Form(...),
    images: List[UploadFile] = File([]),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        if price <= 0:
            raise HTTPException(status_code=400, detail="Price must be greater than 0")
        if len(images) > 10:
            raise HTTPException(status_code=400, detail="Maximum 10 images allowed")

        advertisement = Advertisement(
            title=title,
            description=description,
            price=price,
            connection=connection,
            user_id=current_user.id
        )
        
        db.add(advertisement)
        db.flush()
        
        saved_images = []
        for image in images:
            file_extension = image.filename.split('.')[-1] if '.' in image.filename else 'jpg'
            unique_filename = f"{uuid.uuid4()}.{file_extension}"
            file_path = UPLOAD_DIRECTORY / unique_filename
            
            save_upload_file(image, file_path)
            
            db_image = Image(
                filename=image.filename,
                file_path=unique_filename
            )
            db.add(db_image)
            db.flush()
            
            advertisement.images.append(db_image)
            saved_images.append(unique_filename)
        
        db.commit()
        db.refresh(advertisement)
        
        # Преобразуем в response model
        response_data = {
            "id": advertisement.id,
            "title": advertisement.title,
            "description": advertisement.description,
            "connection": advertisement.connection,
            "price": advertisement.price,
            "user_id": advertisement.user_id,
            "created_at": advertisement.created_at,
            "images": saved_images
        }
        
        return response_data
    
    except Exception as e:
        db.rollback()
        print(f"Error creating advertisement: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/advertisements", response_model=List[AdvertisementResponse])
async def get_advertisements(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    advertisements = db.query(Advertisement).offset(skip).limit(limit).all()
    
    result = []
    for ad in advertisements:
        ad_data = {
            "id": ad.id,
            "title": ad.title,
            "description": ad.description,
            "connection": ad.connection,
            "price": ad.price,
            "user_id": ad.user_id,
            "created_at": ad.created_at,
            "images": [image.file_path for image in ad.images]
        }
        result.append(ad_data)
    
    return result

@app.get("/viewadvertisements/{advertisement_id}", response_model=AdvertisementResponse)
async def get_advertisement(
    advertisement_id: int,
    current_user: Optional[User] = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    advertisement = db.query(Advertisement).filter(Advertisement.id == advertisement_id).first()
    if not advertisement:
        raise HTTPException(status_code=404, detail="Advertisement not found")
    
    is_owner = False
    author_data = None
    
    if current_user:
        is_owner = current_user.id == advertisement.user_id
        author = db.query(User).filter(User.id == advertisement.user_id).first()
        author_data = {
            "id": author.id,
            "username": author.username,
            "connection": author.phone,
        }
    
    
    # Преобразуем в response model
    ad_data = {
        "id": advertisement.id,
        "title": advertisement.title,
        "description": advertisement.description,
        "connection": advertisement.connection,
        "price": advertisement.price,
        "user_id": advertisement.user_id,
        "created_at": advertisement.created_at,
        "images": [image.file_path for image in advertisement.images],
        "author": author_data,
        "is_owner": is_owner
    }
    
    return ad_data

@app.get("/public/advertisements/{advertisement_id}", response_model=AdvertisementResponse)
async def get_public_advertisement(
    advertisement_id: int,
    db: Session = Depends(get_db)
):
    advertisement = db.query(Advertisement).filter(Advertisement.id == advertisement_id).first()
    if not advertisement:
        raise HTTPException(status_code=404, detail="Advertisement not found")
    
    author = db.query(User).filter(User.id == advertisement.user_id).first()
    author_data = {
        "id": author.id,
        "username": author.username,
        "connection": None,  # Для публичного доступа не показываем контакты
    }
    
    ad_data = {
        "id": advertisement.id,
        "title": advertisement.title,
        "description": advertisement.description,
        "connection": advertisement.connection,
        "price": advertisement.price,
        "user_id": advertisement.user_id,
        "created_at": advertisement.created_at,
        "images": [image.file_path for image in advertisement.images],
        "author": author_data,
        "is_owner": False  # Для публичного доступа всегда False
    }
    
    return ad_data

@app.get("/advertisements/{advertisement_id}", response_model=AdvertisementResponse)
async def get_advertisement(
    advertisement_id: int,
    current_user: Optional[User] = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    advertisement = db.query(Advertisement).filter(Advertisement.id == advertisement_id).first()
    if not advertisement:
        raise HTTPException(status_code=404, detail="Advertisement not found")
    
    # Проверяем, является ли текущий пользователь владельцем
    is_owner = False
    if current_user:
        is_owner = current_user.id == advertisement.user_id
    
    # Получаем данные автора
    author_data = None
    if current_user and (is_owner or current_user.id):  # Показываем контакты только авторизованным пользователям
        author = db.query(User).filter(User.id == advertisement.user_id).first()
        author_data = {
            "id": author.id,
            "username": author.username,
            "phone": author.phone,
        }
    
    # Преобразуем в response model
    ad_data = {
        "id": advertisement.id,
        "title": advertisement.title,
        "description": advertisement.description,
        "price": advertisement.price,
        "user_id": advertisement.user_id,
        "created_at": advertisement.created_at,
        "images": [image.file_path for image in advertisement.images],
        "author": author_data,
        "is_owner": is_owner
    }
    
    return ad_data

@app.put("/advertisements/put/{advertisement_id}", response_model=AdvertisementResponse)
async def update_advertisement(
    advertisement_id: int,
    title: str = Form(None),
    connection: str = Form(None),
    description: str = Form(None),
    price: float = Form(None),
    images: List[UploadFile] = File([]),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    advertisement = db.query(Advertisement).filter(Advertisement.id == advertisement_id).first()
    if not advertisement:
        raise HTTPException(status_code=404, detail="Advertisement not found")
    
    if advertisement.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    
    try:
        # Обновляем поля, если они переданы
        if title is not None:
            advertisement.title = title
        if description is not None:
            advertisement.description = description
        if connection is not None:
            advertisement.connection = connection
        if price is not None:
            if price <= 0:
                raise HTTPException(status_code=400, detail="Price must be greater than 0")
            advertisement.price = price
        
        # Обновляем изображения, если переданы новые
        # if images:
        #     if len(images) > 10:
        #         raise HTTPException(status_code=400, detail="Maximum 10 images allowed")
            
        #     # Удаляем старые изображения
        #     for image in advertisement.images:
        #         image_path = UPLOAD_DIRECTORY / image.file_path
        #         if image_path.exists():
        #             image_path.unlink()
        #         db.delete(image)
            
        #     # Добавляем новые изображения
        #     saved_images = []
        #     for image in images:
        #         file_extension = image.filename.split('.')[-1] if '.' in image.filename else 'jpg'
        #         unique_filename = f"{uuid.uuid4()}.{file_extension}"
        #         file_path = UPLOAD_DIRECTORY / unique_filename
                
        #         save_upload_file(image, file_path)
                
        #         db_image = Image(
        #             filename=image.filename,
        #             file_path=unique_filename
        #         )
        #         db.add(db_image)
        #         advertisement.images.append(db_image)
        #         saved_images.append(unique_filename)
        
        advertisement.updated_at = datetime.datetime.utcnow()
        db.commit()
        db.refresh(advertisement)
        
        # Формируем ответ
        ad_data = {
            "id": advertisement.id,
            "title": advertisement.title,
            "description": advertisement.description,
            "connection": advertisement.connection,
            "price": advertisement.price,
            "user_id": advertisement.user_id,
            "created_at": advertisement.created_at,
            # "images": [image.file_path for image in advertisement.images],
            "is_owner": True
        }
        
        return ad_data
    
    except Exception as e:
        db.rollback()
        print(f"Error updating advertisement: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.delete("/advertisements/{advertisement_id}")
async def delete_advertisement(
    advertisement_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    advertisement = db.query(Advertisement).filter(Advertisement.id == advertisement_id).first()
    if not advertisement:
        raise HTTPException(status_code=404, detail="Advertisement not found")
    
    if advertisement.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    
    try:
        # Удаляем файлы изображений
        for image in advertisement.images:
            image_path = UPLOAD_DIRECTORY / image.file_path
            if image_path.exists():
                image_path.unlink()
        
        # Удаляем запись из базы
        db.delete(advertisement)
        db.commit()
        
        return {"message": "Advertisement deleted successfully"}
    
    except Exception as e:
        db.rollback()
        print(f"Error deleting advertisement: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/images/{image_filename}")
async def get_image(image_filename: str):
    image_path = UPLOAD_DIRECTORY / image_filename
    if not image_path.exists():
        raise HTTPException(status_code=404, detail="Image not found")
    return FileResponse(image_path)
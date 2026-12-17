from typing import Annotated, List
from sqlalchemy import Column, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from services.redis_stats import r, init_visits, get_visits, increment_visit
from pydantic import BaseModel, field_validator, ConfigDict
from fastapi import FastAPI, Request, UploadFile, File, HTTPException, Depends
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pathlib import Path
import uuid

# Database configurations
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# SQLAlchemy model
class ItemDB(Base):
    __tablename__ = "items"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    description = Column(String, index=True)


Base.metadata.create_all(bind=engine)

# Define Item model
class Item(BaseModel):
    id: int | None = None
    name: str
    description: str | None = None

    model_config = ConfigDict(from_attributes = True)

# Define User model
class User(BaseModel):
    name: str
    items: List[Item] = []

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request, db: Session = Depends(get_db)):
    redis_status = "disconnected"
    count_visits = 0
    try:
        if r.ping():
            increment_visit()
            redis_status = "connected"
            count_visits = get_visits()
    except Exception:
        redis_status = "disconnected"
        count_visits = 0
    
    db_items = db.query(ItemDB).all()

    if db_items:
        items = [Item.model_validate(item) for item in db_items]
    else:
        items = [
            Item(id=1, name="Предмет 1", description="Тестовый предмет"),
            Item(id=2, name="Предмет 2", description="Тестовый предмет"),
            Item(id=3, name="Предмет 3", description="Тестовый предмет"),
        ]

    user = User(name="Александр", items=items)
    message = "Добро пожаловать в  FastAPI CRUD!"

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "message": message,
            "redis_status": redis_status,
            "visit_count": count_visits,
            "user": user,
        },
    )


UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)
ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg"}
ALLOWED_MIME_TYPES = {"image/png", "image/jpeg", "image/jpg"}


@app.post("/upload/")
async def upload_files(files: Annotated[List[UploadFile], File(description="Загрузите PNG или JPG")]):
    results = []
    
    for file in files:
        ext = Path(file.filename).suffix.lower()
        if ext not in ALLOWED_EXTENSIONS or file.content_type not in ALLOWED_MIME_TYPES:
            raise HTTPException(
                status_code=400,
                detail=f"Файл {file.filename} не является png или jpg"
            )
        
        # Здесь уникальное имя, чтобы не было перезаписи
        # Unique name for correct writing
        unique_name = f"{uuid.uuid4().hex}{ext}"
        file_path = UPLOAD_DIR / unique_name
        content = await file.read()
        with open(file_path, "wb") as f:
            f.write(content)
        results.append({
            "original_filename": file.filename,
            "saved_filename": unique_name,
            "size": len(content),
            "content_type": file.content_type,
        })
    return {"message": "Файлы успешно загружены", "files": results}

# CRUD

# CREATE
@app.post("/items/", response_model=Item)
def create_item(item: Item, db: Session = Depends(get_db)):
    db_item = ItemDB(name=item.name, description=item.description)
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item

# READ
@app.get("/items/", response_model=List[Item])
def read_items(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    items = db.query(ItemDB).offset(skip).limit(limit).all()
    return items
 
@app.get("/items/{item_id}", response_model=Item)
def read_item(item_id: int, db: Session = Depends(get_db)):
    db_item = db.query(ItemDB).filter(ItemDB.id == item_id).first()
    if db_item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return db_item

# UPDATE
@app.put("/items/{item_id}", response_model=Item)
def update_item(item_id: int, item: Item, db: Session = Depends(get_db)):
    db_item = db.query(ItemDB).filter(ItemDB.id == item_id).first()
    if db_item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    db_item.name = item.name
    db_item.description = item.description
    db.commit()
    db.refresh(db_item)
    return db_item

# DELETE
@app.delete("/items/{item_id}")
def delete_item(item_id: int, db: Session = Depends(get_db)):
    db_item = db.query(ItemDB).filter(ItemDB.id == item_id).first()
    if db_item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    db.delete(db_item)
    db.commit()
    return {"message": "Item deleted", "id": item_id}


# REDIS 
@app.post("/stats/visit")
def increment_visit_route():
    try:
        new_count = increment_visit()
        return {"visits": new_count}
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Redis unavailable: {e}")

@app.get("/stats/visits")
def get_visits_route():
    try:
        count = get_visits()
        return {"visits": count}
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Redis unavailable: {e}")

@app.on_event("startup")
def startup_event():
    try:
        init_visits()
    except Exception as e:
        print(f"[startup] Redis unavailable, continuing without it: {e}")

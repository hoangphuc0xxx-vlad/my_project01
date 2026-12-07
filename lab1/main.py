from contextlib import asynccontextmanager
from decimal import Decimal
from pathlib import Path
from typing import Annotated
from fastapi import FastAPI, Depends, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field, ValidationError, field_validator
from sqlalchemy.orm import Session
from sqlalchemy import inspect, text
from datetime import datetime, timezone
from fastapi import HTTPException
try:
    from .database import Base, SessionLocal, engine
    from .models import Product
except ImportError:
    from database import Base, SessionLocal, engine
    from models import Product

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    # create_all không thêm cột vào bảng đã tồn tại.
    with engine.begin() as connection:
        columns = {column['name'] for column in inspect(connection).get_columns('Products')}
        if 'deleted_at' not in columns:
            connection.execute(text('ALTER TABLE "Products" ADD COLUMN deleted_at TIMESTAMP WITH TIME ZONE NULL'))
    yield

app = FastAPI(title='Quản lý sản phẩm - Lab 1, 2, 3', lifespan=lifespan)
templates = Jinja2Templates(directory=str(Path(__file__).parent))

def get_db():
    with SessionLocal() as db:
        yield db

class ProductInput(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    price: Decimal = Field(ge=0, max_digits=18, decimal_places=2)
    quantity: int = Field(ge=0, le=2147483647)
    description: str = ''

    @field_validator('name', mode='before')
    @classmethod
    def trim_name(cls, value):
        return value.strip() if isinstance(value, str) else value

def save_product(data, db):
    product = Product(**data.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product

def render_page(request, db, **context):
    return templates.TemplateResponse(request=request, name='index.html', context={
        'products': db.query(Product).filter(Product.deleted_at.is_(None)).order_by(Product.id.desc()).all(),
        'saved': request.query_params.get('saved') == '1', **context,
        'deleted': request.query_params.get('deleted') == '1',
    }, status_code=422 if context.get('error') else 200)

@app.get('/')
def home(request: Request, db: Session = Depends(get_db)):
    return render_page(request, db)

@app.post('/products')
def create_product(request: Request, name: Annotated[str, Form()], price: Annotated[str, Form()],
                   quantity: Annotated[str, Form()], description: Annotated[str, Form()] = '',
                   db: Session = Depends(get_db)):
    values = dict(name=name, price=price, quantity=quantity, description=description)
    try:
        data = ProductInput(**values)
    except ValidationError:
        return render_page(request, db, values=values, error='Vui lòng nhập tên hợp lệ (tối đa 200 ký tự), giá không âm (tối đa 16 chữ số và 2 số thập phân), số lượng nguyên từ 0 đến 2147483647.')
    save_product(data, db)
    return RedirectResponse('/?saved=1', status_code=303)

@app.get('/api/products')
def list_products(db: Session = Depends(get_db)):
    return db.query(Product).filter(Product.deleted_at.is_(None)).order_by(Product.id.desc()).all()

@app.post('/api/products', status_code=201)
def api_create_product(data: ProductInput, db: Session = Depends(get_db)):
    return save_product(data, db)


def find_product(product_id, db):
    product = db.query(Product).filter(Product.id == product_id, Product.deleted_at.is_(None)).first()
    if product is None:
        raise HTTPException(status_code=404, detail='Không tìm thấy sản phẩm')
    return product


def update_product(product, data, db):
    for key, value in data.model_dump().items():
        setattr(product, key, value)
    db.commit()
    db.refresh(product)
    return product


@app.get('/products/{product_id}/edit')
def edit_product(product_id: int, request: Request, db: Session = Depends(get_db)):
    product = find_product(product_id, db)
    values = {key: getattr(product, key) for key in ProductInput.model_fields}
    return render_page(request, db, values=values, editing_id=product.id)


@app.post('/products/{product_id}/edit')
def submit_edit(product_id: int, request: Request, name: Annotated[str, Form()],
                price: Annotated[str, Form()], quantity: Annotated[str, Form()],
                description: Annotated[str, Form()] = '', db: Session = Depends(get_db)):
    product = find_product(product_id, db)
    values = dict(name=name, price=price, quantity=quantity, description=description)
    try:
        data = ProductInput(**values)
    except ValidationError:
        return render_page(request, db, values=values, editing_id=product_id,
                           error='Thông tin chưa hợp lệ. Kiểm tra tên, giá và số lượng.')
    update_product(product, data, db)
    return RedirectResponse('/?saved=1', status_code=303)


def soft_delete(product_id, db):
    product = find_product(product_id, db)
    product.deleted_at = datetime.now(timezone.utc)
    db.commit()


@app.post('/products/{product_id}/delete')
def delete_product(product_id: int, db: Session = Depends(get_db)):
    soft_delete(product_id, db)
    return RedirectResponse('/?deleted=1', status_code=303)


@app.put('/api/products/{product_id}')
def api_update_product(product_id: int, data: ProductInput, db: Session = Depends(get_db)):
    return update_product(find_product(product_id, db), data, db)


@app.delete('/api/products/{product_id}', status_code=204)
def api_delete_product(product_id: int, db: Session = Depends(get_db)):
    soft_delete(product_id, db)

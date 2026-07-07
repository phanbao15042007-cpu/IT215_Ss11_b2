from fastapi import FastAPI, Depends, Request, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from datetime import datetime, timezone
from typing import Any

DATABASE_URL = "mysql+pymysql://root:password@localhost:3306/ecommerce_db"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class SmartHomePlanModel(Base):
    __tablename__ = "smart_home_plans"
    id = Column(Integer, primary_key=True, autoincrement=True)
    plan_code = Column(String(50), unique=True, nullable=False)
    plan_name = Column(String(255), nullable=False)
    device_quantity = Column(Integer, nullable=False)
    price = Column(Float, nullable=False)

class SmartHomePlanCreate(BaseModel):
    plan_code: str = Field(min_length=2)
    plan_name: str = Field(min_length=5)
    device_quantity: int = Field(gt=0)
    price: float = Field(gt=0)

app = FastAPI()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def format_response(status_code: int, message: str, error: str | None, data: Any, path: str) -> dict:
    return {
        "statusCode": status_code,
        "message": message,
        "error": error,
        "data": data,
        "path": path,
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    }

@app.post("/smart-home-plans", status_code=status.HTTP_201_CREATED)
def create_plan(request: Request, plan: SmartHomePlanCreate, db: Session = Depends(get_db)):
    try:
        new_plan = SmartHomePlanModel(
            plan_code=plan.plan_code,
            plan_name=plan.plan_name,
            device_quantity=plan.device_quantity,
            price=plan.price
        )
        db.add(new_plan)
        db.commit()
        db.refresh(new_plan)
        
        return format_response(
            status_code=status.HTTP_201_CREATED,
            message="Thêm mới gói thiết bị thành công",
            error=None,
            data=new_plan,
            path=request.url.path
        )
    except Exception as e:
        db.rollback()
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=format_response(
                status_code=status.HTTP_400_BAD_REQUEST,
                message="Mã gói thiết bị đã tồn tại hoặc lỗi dữ liệu",
                error="Bad Request",
                data=None,
                path=request.url.path
            )
        )

@app.get("/smart-home-plans")
def get_plans(request: Request, db: Session = Depends(get_db)):
    plans = db.query(SmartHomePlanModel).all()
    return format_response(
        status_code=status.HTTP_200_OK,
        message="Lấy danh sách thành công",
        error=None,
        data=plans,
        path=request.url.path
    )

@app.get("/smart-home-plans/{plan_id}")
def get_plan_detail(plan_id: int, request: Request, db: Session = Depends(get_db)):
    plan = db.query(SmartHomePlanModel).filter(SmartHomePlanModel.id == plan_id).first()
    if not plan:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=format_response(
                status_code=status.HTTP_404_NOT_FOUND,
                message="Không tìm thấy gói thiết bị",
                error="Not Found",
                data=None,
                path=request.url.path
            )
        )
    return format_response(
        status_code=status.HTTP_200_OK,
        message="Lấy chi tiết thành công",
        error=None,
        data=plan,
        path=request.url.path
    )

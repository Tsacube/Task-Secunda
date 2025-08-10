from fastapi import FastAPI, Depends, HTTPException, Query, Header
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
import os
from dotenv import load_dotenv

from app import crud, models, schemas
from app.database import SessionLocal, engine

load_dotenv()

# Создаем таблицы
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Справочник организаций API",
    description="REST API для работы со справочником организаций, зданий и деятельности",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Добавляем CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API ключ для аутентификации
API_KEY = os.getenv("API_KEY", "test-api-key-12345")

def verify_api_key(x_api_key: str = Header(..., alias="X-API-Key")):
    """Проверка API ключа"""
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Неверный API ключ")
    return x_api_key

def get_db():
    """Зависимость для получения сессии базы данных"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/", tags=["Информация"])
def read_root():
    """Корневой эндпоинт"""
    return {"message": "Справочник организаций API", "version": "1.0.0"}

# Эндпоинты для зданий
@app.get("/buildings/", response_model=List[schemas.Building], tags=["Здания"])
def read_buildings(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Получить список всех зданий"""
    buildings = crud.get_buildings(db, skip=skip, limit=limit)
    return buildings

@app.get("/buildings/{building_id}", response_model=schemas.Building, tags=["Здания"])
def read_building(
    building_id: int, 
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Получить информацию о здании по ID"""
    building = crud.get_building(db, building_id=building_id)
    if building is None:
        raise HTTPException(status_code=404, detail="Здание не найдено")
    return building

@app.post("/buildings/", response_model=schemas.Building, tags=["Здания"])
def create_building(
    building: schemas.BuildingCreate, 
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Создать новое здание"""
    return crud.create_building(db=db, building=building)

# Эндпоинты для деятельности
@app.get("/activities/", response_model=List[schemas.Activity], tags=["Деятельность"])
def read_activities(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Получить список всех видов деятельности"""
    activities = crud.get_activities(db, skip=skip, limit=limit)
    return activities

@app.get("/activities/tree/", tags=["Деятельность"])
def read_activities_tree(
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Получить дерево деятельностей"""
    activities = crud.get_activities_tree(db)
    return activities

@app.get("/activities/{activity_id}", response_model=schemas.Activity, tags=["Деятельность"])
def read_activity(
    activity_id: int, 
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Получить информацию о деятельности по ID"""
    activity = crud.get_activity(db, activity_id=activity_id)
    if activity is None:
        raise HTTPException(status_code=404, detail="Деятельность не найдена")
    return activity

@app.post("/activities/", response_model=schemas.Activity, tags=["Деятельность"])
def create_activity(
    activity: schemas.ActivityCreate, 
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Создать новый вид деятельности"""
    try:
        return crud.create_activity(db=db, activity=activity)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

# Эндпоинты для организаций
@app.get("/organizations/", response_model=List[schemas.Organization], tags=["Организации"])
def read_organizations(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Получить список всех организаций"""
    organizations = crud.get_organizations(db, skip=skip, limit=limit)
    return organizations

@app.get("/organizations/{organization_id}", response_model=schemas.Organization, tags=["Организации"])
def read_organization(
    organization_id: int, 
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Получить информацию об организации по ID"""
    organization = crud.get_organization(db, organization_id=organization_id)
    if organization is None:
        raise HTTPException(status_code=404, detail="Организация не найдена")
    return organization

@app.post("/organizations/", response_model=schemas.Organization, tags=["Организации"])
def create_organization(
    organization: schemas.OrganizationCreate, 
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Создать новую организацию"""
    return crud.create_organization(db=db, organization=organization)

# Эндпоинты для поиска организаций согласно заданию
@app.get("/organizations/building/{building_id}", response_model=List[schemas.Organization], tags=["Поиск"])
def read_organizations_by_building(
    building_id: int, 
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Получить список всех организаций в конкретном здании"""
    organizations = crud.get_organizations_by_building(db, building_id=building_id)
    return organizations

@app.get("/organizations/activity/{activity_id}", response_model=List[schemas.Organization], tags=["Поиск"])
def read_organizations_by_activity(
    activity_id: int, 
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Получить список всех организаций по виду деятельности"""
    organizations = crud.get_organizations_by_activity(db, activity_id=activity_id)
    return organizations

@app.get("/organizations/activity-tree/{activity_id}", response_model=List[schemas.Organization], tags=["Поиск"])
def read_organizations_by_activity_tree(
    activity_id: int, 
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Получить организации по дереву деятельности (включая дочерние)"""
    organizations = crud.get_organizations_by_activity_tree(db, activity_id=activity_id)
    return organizations

@app.get("/organizations/search/", response_model=List[schemas.Organization], tags=["Поиск"])
def search_organizations_by_name(
    name: str = Query(..., description="Название организации для поиска"),
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Поиск организаций по названию"""
    organizations = crud.search_organizations_by_name(db, name=name)
    return organizations

@app.post("/organizations/geo-search/", response_model=List[schemas.Organization], tags=["Поиск"])
def search_organizations_by_geo(
    geo_params: schemas.GeoSearchParams,
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Поиск организаций по географическим координатам (радиус или прямоугольная область)"""
    if geo_params.radius_km:
        # Поиск по радиусу
        organizations = crud.get_organizations_in_radius(
            db, 
            lat=geo_params.latitude, 
            lon=geo_params.longitude, 
            radius_km=geo_params.radius_km
        )
    elif all([geo_params.min_lat, geo_params.max_lat, geo_params.min_lon, geo_params.max_lon]):
        # Поиск по прямоугольной области
        organizations = crud.get_organizations_in_rectangle(
            db,
            min_lat=geo_params.min_lat,
            max_lat=geo_params.max_lat,
            min_lon=geo_params.min_lon,
            max_lon=geo_params.max_lon
        )
    else:
        raise HTTPException(
            status_code=400, 
            detail="Необходимо указать либо radius_km, либо все параметры прямоугольной области"
        )
    
    return organizations

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_, func
from typing import List, Optional
import math
from app import models, schemas

# CRUD операции для зданий
def get_building(db: Session, building_id: int):
    return db.query(models.Building).filter(models.Building.id == building_id).first()

def get_buildings(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Building).offset(skip).limit(limit).all()

def create_building(db: Session, building: schemas.BuildingCreate):
    db_building = models.Building(**building.dict())
    db.add(db_building)
    db.commit()
    db.refresh(db_building)
    return db_building

# CRUD операции для деятельности
def get_activity(db: Session, activity_id: int):
    return db.query(models.Activity).filter(models.Activity.id == activity_id).first()

def get_activities(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Activity).offset(skip).limit(limit).all()

def get_activities_tree(db: Session):
    """Получить дерево деятельностей"""
    return db.query(models.Activity).filter(models.Activity.parent_id.is_(None)).all()

def get_activity_level(db: Session, activity_id: int) -> int:
    """Получить уровень вложенности деятельности"""
    level = 0
    current_activity = get_activity(db, activity_id)
    while current_activity and current_activity.parent_id:
        level += 1
        current_activity = get_activity(db, current_activity.parent_id)
        if level >= 3:  # Ограничение на 3 уровня
            break
    return level

def create_activity(db: Session, activity: schemas.ActivityCreate):
    """Создать новый вид деятельности с проверкой уровня вложенности"""
    if activity.parent_id:
        parent_level = get_activity_level(db, activity.parent_id)
        if parent_level >= 3:
            raise ValueError("Превышен максимальный уровень вложенности (3 уровня)")
    
    db_activity = models.Activity(**activity.dict())
    db.add(db_activity)
    db.commit()
    db.refresh(db_activity)
    return db_activity

# CRUD операции для телефонов
def get_phone_by_number(db: Session, number: str):
    return db.query(models.Phone).filter(models.Phone.number == number).first()

def create_phone(db: Session, phone: schemas.PhoneCreate):
    db_phone = models.Phone(**phone.dict())
    db.add(db_phone)
    db.commit()
    db.refresh(db_phone)
    return db_phone

# CRUD операции для организаций
def get_organization(db: Session, organization_id: int):
    return db.query(models.Organization).options(
        joinedload(models.Organization.building),
        joinedload(models.Organization.phones),
        joinedload(models.Organization.activities)
    ).filter(models.Organization.id == organization_id).first()

def get_organizations(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Organization).options(
        joinedload(models.Organization.building),
        joinedload(models.Organization.phones),
        joinedload(models.Organization.activities)
    ).offset(skip).limit(limit).all()

def get_organizations_by_building(db: Session, building_id: int):
    """Получить все организации в конкретном здании"""
    return db.query(models.Organization).options(
        joinedload(models.Organization.building),
        joinedload(models.Organization.phones),
        joinedload(models.Organization.activities)
    ).filter(models.Organization.building_id == building_id).all()

def get_organizations_by_activity(db: Session, activity_id: int):
    """Получить все организации по виду деятельности"""
    return db.query(models.Organization).options(
        joinedload(models.Organization.building),
        joinedload(models.Organization.phones),
        joinedload(models.Organization.activities)
    ).join(models.organization_activity).filter(
        models.organization_activity.c.activity_id == activity_id
    ).all()

def get_organizations_by_activity_tree(db: Session, activity_id: int):
    """Получить организации по дереву деятельности (включая дочерние)"""
    # Получаем все дочерние деятельности (максимум 3 уровня)
    activity_ids = [activity_id]
    current_activities = [activity_id]
    
    for _ in range(3):  # Максимум 3 уровня вложенности
        children = db.query(models.Activity).filter(
            models.Activity.parent_id.in_(current_activities)
        ).all()
        if not children:
            break
        current_activities = [child.id for child in children]
        activity_ids.extend(current_activities)
    
    return db.query(models.Organization).options(
        joinedload(models.Organization.building),
        joinedload(models.Organization.phones),
        joinedload(models.Organization.activities)
    ).join(models.organization_activity).filter(
        models.organization_activity.c.activity_id.in_(activity_ids)
    ).all()

def search_organizations_by_name(db: Session, name: str):
    """Поиск организаций по названию"""
    return db.query(models.Organization).options(
        joinedload(models.Organization.building),
        joinedload(models.Organization.phones),
        joinedload(models.Organization.activities)
    ).filter(models.Organization.name.ilike(f"%{name}%")).all()

def get_organizations_in_radius(db: Session, lat: float, lon: float, radius_km: float):
    """Получить организации в заданном радиусе"""
    # Простая формула гаверсинуса для расчета расстояния
    def haversine_distance(lat1, lon1, lat2, lon2):
        R = 6371  # Радиус Земли в км
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        a = (math.sin(dlat/2)**2 + 
             math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * 
             math.sin(dlon/2)**2)
        c = 2 * math.asin(math.sqrt(a))
        return R * c
    
    organizations = db.query(models.Organization).options(
        joinedload(models.Organization.building),
        joinedload(models.Organization.phones),
        joinedload(models.Organization.activities)
    ).all()
    
    result = []
    for org in organizations:
        distance = haversine_distance(lat, lon, org.building.latitude, org.building.longitude)
        if distance <= radius_km:
            result.append(org)
    
    return result

def get_organizations_in_rectangle(db: Session, min_lat: float, max_lat: float, min_lon: float, max_lon: float):
    """Получить организации в прямоугольной области"""
    return db.query(models.Organization).options(
        joinedload(models.Organization.building),
        joinedload(models.Organization.phones),
        joinedload(models.Organization.activities)
    ).join(models.Building).filter(
        and_(
            models.Building.latitude >= min_lat,
            models.Building.latitude <= max_lat,
            models.Building.longitude >= min_lon,
            models.Building.longitude <= max_lon
        )
    ).all()

def create_organization(db: Session, organization: schemas.OrganizationCreate):
    # Создаем организацию
    db_organization = models.Organization(
        name=organization.name,
        building_id=organization.building_id
    )
    db.add(db_organization)
    db.commit()
    db.refresh(db_organization)
    
    # Добавляем телефоны
    for phone_number in organization.phone_numbers:
        existing_phone = get_phone_by_number(db, phone_number)
        if existing_phone:
            db_organization.phones.append(existing_phone)
        else:
            new_phone = create_phone(db, schemas.PhoneCreate(number=phone_number))
            db_organization.phones.append(new_phone)
    
    # Добавляем деятельности
    for activity_id in organization.activity_ids:
        activity = get_activity(db, activity_id)
        if activity:
            db_organization.activities.append(activity)
    
    db.commit()
    db.refresh(db_organization)
    return db_organization

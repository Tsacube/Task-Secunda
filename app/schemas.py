from pydantic import BaseModel, Field, validator
from typing import List, Optional
from datetime import datetime

# Схемы для зданий
class BuildingBase(BaseModel):
    address: str = Field(..., description="Адрес здания")
    latitude: float = Field(..., description="Широта", ge=-90, le=90)
    longitude: float = Field(..., description="Долгота", ge=-180, le=180)

class BuildingCreate(BuildingBase):
    pass

class Building(BuildingBase):
    id: int
    
    class Config:
        from_attributes = True

# Схемы для деятельности
class ActivityBase(BaseModel):
    name: str = Field(..., description="Название деятельности")
    parent_id: Optional[int] = Field(None, description="ID родительской деятельности")

class ActivityCreate(ActivityBase):
    pass

class Activity(ActivityBase):
    id: int
    children: List['Activity'] = []
    
    class Config:
        from_attributes = True

# Схемы для телефонов
class PhoneBase(BaseModel):
    number: str = Field(..., description="Номер телефона")

class PhoneCreate(PhoneBase):
    pass

class Phone(PhoneBase):
    id: int
    
    class Config:
        from_attributes = True

# Схемы для организаций
class OrganizationBase(BaseModel):
    name: str = Field(..., description="Название организации")
    building_id: int = Field(..., description="ID здания")

class OrganizationCreate(OrganizationBase):
    phone_numbers: List[str] = Field(..., description="Список номеров телефонов")
    activity_ids: List[int] = Field(..., description="Список ID видов деятельности")

class Organization(OrganizationBase):
    id: int
    building: Building
    phones: List[Phone] = []
    activities: List[Activity] = []
    
    class Config:
        from_attributes = True

# Схемы для поиска
class GeoSearchParams(BaseModel):
    latitude: float = Field(..., description="Широта центра поиска", ge=-90, le=90)
    longitude: float = Field(..., description="Долгота центра поиска", ge=-180, le=180)
    radius_km: Optional[float] = Field(None, description="Радиус поиска в километрах", gt=0)
    min_lat: Optional[float] = Field(None, description="Минимальная широта для прямоугольной области", ge=-90, le=90)
    max_lat: Optional[float] = Field(None, description="Максимальная широта для прямоугольной области", ge=-90, le=90)
    min_lon: Optional[float] = Field(None, description="Минимальная долгота для прямоугольной области", ge=-180, le=180)
    max_lon: Optional[float] = Field(None, description="Максимальная долгота для прямоугольной области", ge=-180, le=180)

    @validator('radius_km')
    def validate_radius(cls, v):
        if v is not None and v <= 0:
            raise ValueError('Радиус должен быть больше 0')
        return v

    @validator('min_lat', 'max_lat')
    def validate_lat_bounds(cls, v, values):
        if v is not None:
            if 'min_lat' in values and 'max_lat' in values and values['min_lat'] and values['max_lat']:
                if values['min_lat'] >= values['max_lat']:
                    raise ValueError('min_lat должна быть меньше max_lat')
        return v

    @validator('min_lon', 'max_lon')
    def validate_lon_bounds(cls, v, values):
        if v is not None:
            if 'min_lon' in values and 'max_lon' in values and values['min_lon'] and values['max_lon']:
                if values['min_lon'] >= values['max_lon']:
                    raise ValueError('min_lon должна быть меньше max_lon')
        return v

# Обновляем forward references
Activity.model_rebuild()

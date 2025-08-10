from sqlalchemy.orm import Session
from app.database import SessionLocal, engine
from app import models, crud, schemas

def init_db():
    """Инициализация базы данных тестовыми данными"""
    db = SessionLocal()
    
    try:
        # Создаем здания
        buildings_data = [
            {"address": "г. Москва, ул. Ленина 1, офис 3", "latitude": 55.7558, "longitude": 37.6176},
            {"address": "г. Москва, ул. Тверская 10", "latitude": 55.7600, "longitude": 37.6100},
            {"address": "г. Москва, ул. Арбат 15", "latitude": 55.7500, "longitude": 37.5900},
            {"address": "г. Санкт-Петербург, Невский проспект 25", "latitude": 59.9311, "longitude": 30.3609},
            {"address": "г. Екатеринбург, ул. Мира 5", "latitude": 56.8519, "longitude": 60.6122},
        ]
        
        buildings = []
        for building_data in buildings_data:
            building = crud.create_building(db, schemas.BuildingCreate(**building_data))
            buildings.append(building)
            print(f"Создано здание: {building.address}")
        
        # Создаем деятельности (максимум 3 уровня вложенности)
        activities_data = [
            {"name": "Еда", "parent_id": None},  # Уровень 1
            {"name": "Автомобили", "parent_id": None},  # Уровень 1
            {"name": "Мясная продукция", "parent_id": 1},  # Уровень 2
            {"name": "Молочная продукция", "parent_id": 1},  # Уровень 2
            {"name": "Грузовые", "parent_id": 2},  # Уровень 2
            {"name": "Легковые", "parent_id": 2},  # Уровень 2
            {"name": "Запчасти", "parent_id": 6},  # Уровень 3
            {"name": "Аксессуары", "parent_id": 6},  # Уровень 3
        ]
        
        activities = []
        for activity_data in activities_data:
            try:
                activity = crud.create_activity(db, schemas.ActivityCreate(**activity_data))
                activities.append(activity)
                print(f"Создана деятельность: {activity.name}")
            except ValueError as e:
                print(f"Ошибка при создании деятельности {activity_data['name']}: {e}")
        
        # Создаем организации
        organizations_data = [
            {
                "name": "ООО 'Рога и Копыта'",
                "building_id": 1,
                "phone_numbers": ["2-222-222", "3-333-333", "8-923-666-13-13"],
                "activity_ids": [1, 3]
            },
            {
                "name": "ИП 'Молочный рай'",
                "building_id": 2,
                "phone_numbers": ["4-444-444", "5-555-555"],
                "activity_ids": [1, 4]
            },
            {
                "name": "ООО 'АвтоСервис'",
                "building_id": 3,
                "phone_numbers": ["6-666-666"],
                "activity_ids": [2, 6, 7]
            },
            {
                "name": "ИП 'Грузовики-СПб'",
                "building_id": 4,
                "phone_numbers": ["7-777-777", "8-888-888"],
                "activity_ids": [2, 5]
            },
            {
                "name": "ООО 'АвтоАксессуары'",
                "building_id": 5,
                "phone_numbers": ["9-999-999"],
                "activity_ids": [2, 6, 8]
            },
            {
                "name": "ИП 'МясоПром'",
                "building_id": 1,
                "phone_numbers": ["1-111-111"],
                "activity_ids": [1, 3]
            },
        ]
        
        for org_data in organizations_data:
            organization = crud.create_organization(db, schemas.OrganizationCreate(**org_data))
            print(f"Создана организация: {organization.name}")
        
        print("База данных успешно инициализирована тестовыми данными!")
        
    except Exception as e:
        print(f"Ошибка при инициализации базы данных: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    init_db()

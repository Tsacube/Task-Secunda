import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base, get_db
from app.main import app

# Создаем тестовую базу данных
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

@pytest.fixture(scope="function")
def setup_database():
    """Настройка тестовой базы данных"""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

def test_read_root():
    """Тест корневого эндпоинта"""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["message"] == "Справочник организаций API"

def test_read_buildings_unauthorized():
    """Тест доступа к эндпоинту зданий без API ключа"""
    response = client.get("/buildings/")
    assert response.status_code == 422  # Ошибка валидации из-за отсутствующего API ключа

def test_read_buildings_authorized(setup_database):
    """Тест доступа к эндпоинту зданий с API ключом"""
    headers = {"X-API-Key": "test-api-key-12345"}
    response = client.get("/buildings/", headers=headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_create_building(setup_database):
    """Тест создания здания"""
    headers = {"X-API-Key": "test-api-key-12345"}
    building_data = {
        "address": "г. Москва, ул. Тестовая 1",
        "latitude": 55.7558,
        "longitude": 37.6176
    }
    response = client.post("/buildings/", json=building_data, headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["address"] == building_data["address"]
    assert data["latitude"] == building_data["latitude"]
    assert data["longitude"] == building_data["longitude"]

def test_read_activities(setup_database):
    """Тест получения списка деятельностей"""
    headers = {"X-API-Key": "test-api-key-12345"}
    response = client.get("/activities/", headers=headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_create_activity(setup_database):
    """Тест создания деятельности"""
    headers = {"X-API-Key": "test-api-key-12345"}
    activity_data = {
        "name": "Тестовая деятельность",
        "parent_id": None
    }
    response = client.post("/activities/", json=activity_data, headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == activity_data["name"]

def test_create_activity_with_parent(setup_database):
    """Тест создания деятельности с родителем"""
    headers = {"X-API-Key": "test-api-key-12345"}
    
    # Создаем родительскую деятельность
    parent_activity = {
        "name": "Родительская деятельность",
        "parent_id": None
    }
    parent_response = client.post("/activities/", json=parent_activity, headers=headers)
    assert parent_response.status_code == 200
    parent_id = parent_response.json()["id"]
    
    # Создаем дочернюю деятельность
    child_activity = {
        "name": "Дочерняя деятельность",
        "parent_id": parent_id
    }
    child_response = client.post("/activities/", json=child_activity, headers=headers)
    assert child_response.status_code == 200
    data = child_response.json()
    assert data["name"] == child_activity["name"]
    assert data["parent_id"] == parent_id

def test_create_activity_max_levels(setup_database):
    """Тест создания деятельности с превышением максимального уровня вложенности"""
    headers = {"X-API-Key": "test-api-key-12345"}
    
    # Создаем 3 уровня вложенности
    activities = []
    parent_id = None
    
    for i in range(3):
        activity_data = {
            "name": f"Уровень {i+1}",
            "parent_id": parent_id
        }
        response = client.post("/activities/", json=activity_data, headers=headers)
        assert response.status_code == 200
        parent_id = response.json()["id"]
        activities.append(parent_id)
    
    # Пытаемся создать 4-й уровень
    activity_data = {
        "name": "Уровень 4 (должен быть отклонен)",
        "parent_id": activities[-1]
    }
    response = client.post("/activities/", json=activity_data, headers=headers)
    assert response.status_code == 400
    assert "Превышен максимальный уровень вложенности" in response.json()["detail"]

def test_read_organizations(setup_database):
    """Тест получения списка организаций"""
    headers = {"X-API-Key": "test-api-key-12345"}
    response = client.get("/organizations/", headers=headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_create_organization(setup_database):
    """Тест создания организации"""
    headers = {"X-API-Key": "test-api-key-12345"}
    
    # Создаем здание
    building_data = {
        "address": "г. Москва, ул. Тестовая 1",
        "latitude": 55.7558,
        "longitude": 37.6176
    }
    building_response = client.post("/buildings/", json=building_data, headers=headers)
    building_id = building_response.json()["id"]
    
    # Создаем деятельность
    activity_data = {
        "name": "Тестовая деятельность",
        "parent_id": None
    }
    activity_response = client.post("/activities/", json=activity_data, headers=headers)
    activity_id = activity_response.json()["id"]
    
    # Создаем организацию
    organization_data = {
        "name": "Тестовая организация",
        "building_id": building_id,
        "phone_numbers": ["123-456-789"],
        "activity_ids": [activity_id]
    }
    response = client.post("/organizations/", json=organization_data, headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == organization_data["name"]
    assert data["building_id"] == building_id

def test_search_organizations_by_name(setup_database):
    """Тест поиска организаций по названию"""
    headers = {"X-API-Key": "test-api-key-12345"}
    response = client.get("/organizations/search/?name=тест", headers=headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_organizations_by_building(setup_database):
    """Тест получения организаций по зданию"""
    headers = {"X-API-Key": "test-api-key-12345"}
    response = client.get("/organizations/building/1", headers=headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_organizations_by_activity(setup_database):
    """Тест получения организаций по деятельности"""
    headers = {"X-API-Key": "test-api-key-12345"}
    response = client.get("/organizations/activity/1", headers=headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_organizations_by_activity_tree(setup_database):
    """Тест получения организаций по дереву деятельности"""
    headers = {"X-API-Key": "test-api-key-12345"}
    response = client.get("/organizations/activity-tree/1", headers=headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_geo_search_organizations_radius(setup_database):
    """Тест географического поиска организаций по радиусу"""
    headers = {"X-API-Key": "test-api-key-12345"}
    geo_data = {
        "latitude": 55.7558,
        "longitude": 37.6176,
        "radius_km": 5.0
    }
    response = client.post("/organizations/geo-search/", json=geo_data, headers=headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_geo_search_organizations_rectangle(setup_database):
    """Тест географического поиска организаций по прямоугольной области"""
    headers = {"X-API-Key": "test-api-key-12345"}
    geo_data = {
        "latitude": 55.7558,
        "longitude": 37.6176,
        "min_lat": 55.7500,
        "max_lat": 55.7600,
        "min_lon": 37.6100,
        "max_lon": 37.6200
    }
    response = client.post("/organizations/geo-search/", json=geo_data, headers=headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_geo_search_invalid_params(setup_database):
    """Тест географического поиска с неверными параметрами"""
    headers = {"X-API-Key": "test-api-key-12345"}
    geo_data = {
        "latitude": 55.7558,
        "longitude": 37.6176
        # Отсутствуют radius_km и параметры прямоугольной области
    }
    response = client.post("/organizations/geo-search/", json=geo_data, headers=headers)
    assert response.status_code == 400

def test_invalid_api_key(setup_database):
    """Тест с неверным API ключом"""
    headers = {"X-API-Key": "invalid-key"}
    response = client.get("/buildings/", headers=headers)
    assert response.status_code == 401
    assert response.json()["detail"] == "Неверный API ключ"

def test_activity_tree_structure(setup_database):
    """Тест структуры дерева деятельностей"""
    headers = {"X-API-Key": "test-api-key-12345"}
    response = client.get("/activities/tree/", headers=headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)

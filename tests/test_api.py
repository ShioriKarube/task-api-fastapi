import pytest
from fastapi.testclient import TestClient
import main as main_module
from main import app, task_dict

@pytest.fixture
def client():
    return TestClient(app)

@pytest.fixture(autouse=True)
def reset():
    task_dict.clear()
    main_module.current_id = 0
    yield
    task_dict.clear()

def test_create_task(client):
    payload = {
        'title': 'Buy groceries'
    }
    response = client.post('/tasks', json=payload)
    assert response.status_code == 201

def test_create_task_no_body(client):
    response = client.post('/tasks')
    assert response.status_code == 400

def test_create_no_title(client):
    payload = {
        'status': 'Buy groceries'
    }
    response = client.post('/tasks', json=payload)
    assert response.status_code == 400

def test_get_all_task(client):
    payload = {
        'title': 'Buy groceries'
    }
    client.post('/tasks', json=payload)
    response = client.get('/tasks')
    assert response.status_code == 200
    data = response.json()
    assert '0' in data

def test_get_task_by_id(client):
    payload = {
        'title': 'Buy groceries'
    }
    client.post('/tasks', json=payload)
    response = client.get('/tasks/0')
    assert response.status_code == 200
    data = response.json()
    assert 'title' in data

def test_get_task_by_id_not_found(client):
    response = client.get('/tasks/999')
    assert response.status_code == 404

def test_update_task(client):
    payload = {
        'title': 'Buy groceries'
    }
    client.post('/tasks', json=payload)

    update_payload = {
        'title': 'Clean the house'
    }
    response = client.put('/tasks/0', json=update_payload)
    assert response.status_code == 200
    data = response.json()
    assert 'message' in data

def test_update_task_not_found(client):
    payload = {
        'title': 'Test'
    }
    response = client.put('/tasks/999', json=payload)
    assert response.status_code == 404

def test_update_task_no_body(client):
    payload = {
        'title': 'Buy groceries'
    }
    client.post('/tasks', json=payload)
    response = client.put('/tasks/0')
    assert response.status_code == 400

def test_delete_task(client):
    payload = {
        'title': 'Buy groceries'
    }
    client.post('/tasks', json=payload)
    response = client.delete('/tasks/0')
    assert response.status_code == 200
    data = response.json()
    assert 'message' in data

def test_delete_task_not_found(client):
    response = client.delete('/tasks/999')
    assert response.status_code == 404

import pytest
from main import app

async def test_create_task(client):
    payload = {
        'title': 'Buy groceries',
        'description': None,
        'done': False
    }
    response = await client.post('/tasks', json=payload)
    assert response.status_code == 201

async def test_create_task_no_body(client):
    response = await client.post('/tasks')
    assert response.status_code == 422

async def test_create_no_title(client):
    payload = {
        'status': 'Buy groceries',
        'description': None,
        'done': False
    }
    response = await client.post('/tasks', json=payload)
    assert response.status_code == 422

async def test_get_all_task(client):
    payload = {
        'title': 'Buy groceries',
        'description': None,
        'done': False
    }
    create_response = await client.post('/tasks', json=payload)
    response = await client.get('/tasks')
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1

async def test_get_task_by_id(client):
    payload = {
        'title': 'Buy groceries',
        'description': None,
        'done': False
    }
    create_response = await client.post('/tasks', json=payload)
    task_id = create_response.json()['tasks']['id']
    response = await client.get(f'/tasks/{task_id}')
    assert response.status_code == 200
    data = response.json()
    assert 'title' in data

async def test_get_task_by_id_not_found(client):
    response = await client.get('/tasks/999')
    assert response.status_code == 404

async def test_update_task(client):
    payload = {
        'title': 'Buy groceries',
        'description': None,
        'done': False
    }
    create_response = await client.post('/tasks', json=payload)
    task_id = create_response.json()['tasks']['id']

    update_payload = {
        'title': 'Clean the house',
        'description': None,
        'done': False
    }
    response = await client.put(f'/tasks/{task_id}', json=update_payload)
    assert response.status_code == 200
    data = response.json()
    assert 'message' in data

async def test_update_task_not_found(client):
    payload = {
        'title': 'Test',
        'description': None,
        'done': False
    }
    response = await client.put('/tasks/999', json=payload)
    assert response.status_code == 404

async def test_update_task_no_body(client):
    payload = {
        'title': 'Buy groceries',
        'description': None,
        'done': False
    }
    create_response = await client.post('/tasks', json=payload)
    task_id = create_response.json()['tasks']['id']
    response = await client.put(f'/tasks/{task_id}')
    assert response.status_code == 422

async def test_delete_task(client):
    payload = {
        'title': 'Buy groceries',
        'description': None,
        'done': False
    }
    create_response = await client.post('/tasks', json=payload)
    task_id = create_response.json()['tasks']['id']
    response = await client.delete(f'/tasks/{task_id}')
    assert response.status_code == 200
    data = response.json()
    assert 'message' in data

async def test_delete_task_not_found(client):
    response = await client.delete('/tasks/999')
    assert response.status_code == 404

from main import app

async def test_create_task(client, setup_db):
    token = setup_db
    payload = {
        'title': 'Buy groceries',
        'description': None,
        'done': False
    }
    response = await client.post(
        '/tasks',
        json=payload,
        headers={"Authorization": f"Bearer {token}"}
        )
    assert response.status_code == 201

async def test_create_task_no_body(client, setup_db):
    token = setup_db
    response = await client.post(
        '/tasks',
        headers={"Authorization": f"Bearer {token}"}
        )
    assert response.status_code == 422

async def test_create_no_title(client, setup_db):
    token = setup_db
    payload = {
        'status': 'Buy groceries',
        'description': None,
        'done': False
    }
    response = await client.post(
        '/tasks',
        json=payload,
        headers={"Authorization": f"Bearer {token}"}
        )
    assert response.status_code == 422

async def test_get_all_task(client, setup_db):
    token = setup_db
    payload = {
        'title': 'Buy groceries',
        'description': None,
        'done': False
    }
    create_response = await client.post(
        '/tasks',
        json=payload,
        headers={"Authorization": f"Bearer {token}"}
        )
    response = await client.get(
        '/tasks',
        headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1

async def test_get_task_by_id(client, setup_db):
    token = setup_db
    payload = {
        'title': 'Buy groceries',
        'description': None,
        'done': False
    }
    create_response = await client.post(
        '/tasks',
        json=payload,
        headers={"Authorization": f"Bearer {token}"}
        )
    task_id = create_response.json()['id']
    response = await client.get(
        f'/tasks/{task_id}',
        headers={"Authorization": f"Bearer {token}"}
        )
    assert response.status_code == 200
    data = response.json()
    assert 'title' in data

async def test_get_task_by_id_not_found(client, setup_db):
    token = setup_db
    response = await client.get(
        '/tasks/999',
        headers={"Authorization": f"Bearer {token}"}
        )
    assert response.status_code == 404

async def test_update_task(client, setup_db):
    token = setup_db
    payload = {
        'title': 'Buy groceries',
        'description': None,
        'done': False
    }
    create_response = await client.post(
        '/tasks',
        json=payload,
        headers={"Authorization": f"Bearer {token}"}
        )
    task_id = create_response.json()['id']

    update_payload = {
        'title': 'Clean the house',
        'description': None,
        'done': False
    }
    response = await client.put(
        f'/tasks/{task_id}',
        json=update_payload,
        headers={"Authorization": f"Bearer {token}"}
        )
    assert response.status_code == 200
    data = response.json()
    assert 'title' in data

async def test_update_task_not_found(client, setup_db):
    token = setup_db
    payload = {
        'title': 'Test',
        'description': None,
        'done': False
    }
    response = await client.put(
        '/tasks/999',
        json=payload,
        headers={"Authorization": f"Bearer {token}"}
        )
    assert response.status_code == 404

async def test_update_task_no_body(client, setup_db):
    token = setup_db
    payload = {
        'title': 'Buy groceries',
        'description': None,
        'done': False
    }
    create_response = await client.post(
        '/tasks',
        json=payload,
        headers={"Authorization": f"Bearer {token}"}
        )
    task_id = create_response.json()['id']
    response = await client.put(
        f'/tasks/{task_id}',
        headers={"Authorization": f"Bearer {token}"}
        )
    assert response.status_code == 422

async def test_delete_task(client, setup_db):
    token = setup_db
    payload = {
        'title': 'Buy groceries',
        'description': None,
        'done': False
    }
    create_response = await client.post(
        '/tasks',
        json=payload,
        headers={"Authorization": f"Bearer {token}"})
    task_id = create_response.json()['id']
    response = await client.delete(
        f'/tasks/{task_id}',
        headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    data = response.json()
    assert 'message' in data

async def test_delete_task_not_found(client, setup_db):
    token = setup_db
    response = await client.delete(
        '/tasks/999',
        headers={"Authorization": f"Bearer {token}"}
        )
    assert response.status_code == 404

async def test_create_task_unauthorized(client):
    payload = {
        'title': 'Buy groceries',
        'description': None,
        'done': False
    }
    response = await client.post('/tasks', json=payload)
    assert response.status_code == 401

async def test_get_task_unauthorized(client):
    response = await client.get('/tasks')
    assert response.status_code == 401

async def test_update_task_unauthorized(client):
    payload = {
        'title': 'Test',
        'description': None,
        'done': False
    }
    response = await client.put('/tasks/1', json=payload)
    assert response.status_code == 401

async def test_delete_task_unauthorized(client):
    response = await client.delete('/tasks/1')
    assert response.status_code == 401

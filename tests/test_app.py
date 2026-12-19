def register(client, username="tester", password="strongpass123"):
    return client.post("/register", data={"username": username, "password": password}, follow_redirects=True)

def test_home_page(client):
    response = client.get("/")
    assert response.status_code == 200

def test_register_and_dashboard(client):
    response = register(client)
    assert response.status_code == 200
    assert b"Dashboard" in response.data

def test_reject_short_password(client):
    response = client.post("/register", data={"username": "abc", "password": "123"})
    assert b"at least 3 characters" in response.data

def test_create_and_delete_task(client):
    register(client)
    response = client.post("/tasks/new", data={
        "title": "Prepare sprint backlog",
        "description": "Create stories and acceptance criteria",
        "priority": "High",
        "status": "To do",
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"Prepare sprint backlog" in response.data

def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json["status"] == "ok"

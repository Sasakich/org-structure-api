from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_create_department():
    response = client.post(
        "/departments",
        json={
            "name": "Backend"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == "Backend"

def test_cycle_forbidden():
    root = client.post(
        "/departments",
        json={"name": "Root"}
    ).json()

    child = client.post(
        "/departments",
        json={
            "name": "Child",
            "parent_id": root["id"]
        }
    ).json()

    response = client.patch(
        f"/departments/{root['id']}",
        json={
            "parent_id": child["id"]
        }
    )

    assert response.status_code == 409

def test_employee_department_not_found():
    response = client.post(
        "/departments/99999/employees",
        json={
            "full_name": "Ivan Ivanov",
            "position": "Developer"
        }
    )

    assert response.status_code == 404
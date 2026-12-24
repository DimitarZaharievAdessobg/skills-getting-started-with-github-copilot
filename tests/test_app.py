import pytest
from fastapi.testclient import TestClient

import src.app as app_module


@pytest.fixture
def activities(monkeypatch):
    test_activities = {
        "Robotics Club": {
            "description": "Build and program robots",
            "schedule": "Mondays, 3:30 PM",
            "max_participants": 10,
            "participants": ["member@example.com"],
        }
    }
    monkeypatch.setattr(app_module, "activities", test_activities)
    return test_activities


@pytest.fixture
def client(activities):
    with TestClient(app_module.app) as test_client:
        yield test_client


def test_get_activities_returns_activity_data(client, activities):
    # Arrange
    expected_activities = activities

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json() == expected_activities


def test_signup_adds_participant(client, activities):
    # Arrange
    email = "new-member@example.com"

    # Act
    response = client.post(
        "/activities/Robotics%20Club/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Signed up {email} for Robotics Club"
    }
    assert email in activities["Robotics Club"]["participants"]


def test_signup_rejects_duplicate_participant(client, activities):
    # Arrange
    email = "member@example.com"
    original_participants = activities["Robotics Club"]["participants"].copy()

    # Act
    response = client.post(
        "/activities/Robotics%20Club/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 400
    assert response.json() == {
        "detail": "Student already signed up for this activity"
    }
    assert activities["Robotics Club"]["participants"] == original_participants


def test_signup_rejects_unknown_activity(client):
    # Arrange
    email = "new-member@example.com"

    # Act
    response = client.post(
        "/activities/Unknown%20Club/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}


def test_unregister_removes_participant(client, activities):
    # Arrange
    email = "member@example.com"

    # Act
    response = client.delete(
        "/activities/Robotics%20Club/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Unregistered {email} from Robotics Club"
    }
    assert email not in activities["Robotics Club"]["participants"]


def test_unregister_rejects_missing_participant(client, activities):
    # Arrange
    email = "missing-member@example.com"
    original_participants = activities["Robotics Club"]["participants"].copy()

    # Act
    response = client.delete(
        "/activities/Robotics%20Club/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {
        "detail": "Student is not signed up for this activity"
    }
    assert activities["Robotics Club"]["participants"] == original_participants


def test_unregister_rejects_unknown_activity(client):
    # Arrange
    email = "member@example.com"

    # Act
    response = client.delete(
        "/activities/Unknown%20Club/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}

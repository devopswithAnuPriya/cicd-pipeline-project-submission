
import pytest
import mongomock

import app as app_module
from bson.objectid import ObjectId


@pytest.fixture
def client(monkeypatch):
    """
    Create an isolated in-memory MongoDB database
    for every test.
    """

    # Create an in-memory MongoDB client
    test_mongo_client = mongomock.MongoClient()

    # Select the test database
    test_db = test_mongo_client["test_student_db"]

    # Replace the application's database with the test database
    monkeypatch.setattr(app_module, "db", test_db)

    # Enable Flask testing mode
    app_module.app.config["TESTING"] = True

    # Create Flask test client
    client = app_module.app.test_client()

    # Insert predictable test data
    test_student_id = ObjectId("66fddff25f4b5f6a0a123456")

    test_db.students.insert_one({
        "_id": test_student_id,
        "name": "Test Student",
        "email": "test@student.com",
        "course": "Flask"
    })

    yield client

    # Close the in-memory MongoDB client
    test_mongo_client.close()


def test_home_page(client):
    """Test if home page loads correctly."""

    response = client.get("/")

    assert response.status_code == 200
    assert b"Test Student" in response.data


def test_add_student(client):
    """Test adding a new student."""

    data = {
        "name": "New User",
        "email": "new@user.com",
        "course": "Python"
    }

    response = client.post(
        "/add",
        data=data,
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"New User" in response.data


def test_update_student(client):
    """Test updating an existing student."""

    student_id = "66fddff25f4b5f6a0a123456"

    data = {
        "name": "Updated Name",
        "email": "updated@student.com",
        "course": "Updated Course"
    }

    response = client.post(
        f"/update/{student_id}",
        data=data,
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Updated Name" in response.data


def test_delete_student(client):
    """Test deleting a student."""

    # Insert a temporary student
    result = app_module.db.students.insert_one({
        "name": "Temp User",
        "email": "temp@user.com",
        "course": "Temp Course"
    })

    student_id = str(result.inserted_id)

    response = client.get(
        f"/delete/{student_id}",
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Temp User" not in response.data

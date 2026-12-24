import pytest
from unittest.mock import patch
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from models import Student
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database import Base, get_db
from fastapi.testclient import TestClient
from main import app
test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine
)

@pytest.fixture(autouse=True)
def reset_test_database():
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)

def override_get_db():
    
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)
def test_home():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to my first API"
    }
def test_missing_data():
    response=client.get("/db-students/99999")
    assert response.status_code==404
    assert response.json()=={
        "detail":"Student not found"
    }
def test_create_student():
    response=client.post( "/db-students/",json={
        "name": "Myra",
        "age": 24,
        "email": "myra@example.com"
    }
    )
    assert response.status_code==201
    data = response.json()
    assert data["name"] == "Myra"
    assert data["age"]==24
    db = TestingSessionLocal()
    saved_student = db.query(Student).filter(
    Student.name == "Myra"
    ).first()
    assert saved_student is not None
    db.close()
def test_update_student():
    create_response = client.post(
        "/db-students/",
        json={
            "name": "Sohan",
            "age": 29,
            "email": "sohan@example.com"
        }
    )

    student_id = create_response.json()["id"]

    response = client.put(
        f"/db-students/{student_id}",
        json={
            "name": "Ghanshyam",
            "age": 30,
            "email": "ghanshyam@example.com"
        }
    )

    assert response.status_code == 200

    data = response.json()
    assert data["name"] == "Ghanshyam"
    assert data["age"] == 30
    assert data["email"] == "ghanshyam@example.com"

def test_delete_student():
    create_response = client.post(
        "/db-students/",
        json={
            "name": "Sohan",
            "age": 29,
            "email":"sohan@gmail.com"
        }
    )
    student_id = create_response.json()["id"]
    response = client.delete(
        f"/db-students/{student_id}"
        )
    assert response.status_code==200
    db = TestingSessionLocal()
    deleted_student = db.query(Student).filter(
    Student.id == student_id
    ).first()
    assert deleted_student is None
    db.close()

def test_get_students():
    first_response = client.post(
            "/db-students/",
            json={
                "name": "Shubman",
                "age": 28,
                "email":"shubham@example.com"
            }
        )
    second_response = client.post(
            "/db-students/",
            json={
                "name": "Rahul",
                "age": 35,
                "email":"rahul@example.com"
            }
        )
    
    response = client.get(
            "/db-students/"
            )
    assert first_response.status_code==201
    assert second_response.status_code==201
    assert response.status_code==200
    assert len(response.json()) == 2
    assert any(student["name"] == "Shubman" for student in response.json())

def test_invalid_student_age():
      create_response = client.post(
            "/db-students/",
            json={
                "name": "San",
                "age": "hello",
                "email":"san@gmail.com"
            }
      )
      response = client.post(
                  "/db-students/"
                  )
      assert response.status_code == 422

def test_database_age_constraint():
    db = TestingSessionLocal()
    new_student=Student(
        name="Abhishek Roy",
        age=0,
        email="roy@gmail.com"

    )
    db.add(new_student)
    try:
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()
    finally:
        db.close()

def test_create_student_minimum_age_validation():
    response = client.post(
        "/db-students/",
        json={
            "name": "Abhinav Roy",
            "age": 0,
            "email":"nav@gmail.com"
        }
    )
    

    assert response.status_code == 422

def test_update_missing_student():
    
    response = client.put(
            f"/db-students/7869",json={
                "name": "Shershah",
                "age": 89,
                "email":"sher@gmail.com"
                }
            )
    assert response.status_code==404

def test_delete_missing_student():
    response=client.delete(f"/db-students/7869")
    assert response.status_code==404

def test_get_student():
      create_response = client.post(
                "/db-students/",
                json={
                    "name": "Rudra",
                    "age": 27,
                    "email":"rudra@gmail.com"
                }
          )
      student_id = create_response.json()["id"]
      response = client.get(
          f"/db-students/{student_id}")
      assert response.status_code==200
      data = response.json()
      assert data["name"] == "Rudra"
      assert data["age"] == 27
      assert data["email"] == "rudra@gmail.com"

@pytest.mark.parametrize("age", [0, -1, -10])

def test_invalid_age_values(age):
    response = client.post(
        "/db-students/",json={
            "name": "Rinku",
            "age": age,
            "email":"rinku@gmail.com"
                    }
              )
    assert response.status_code==422

def test_create_student_database_error():
    with patch.object(Session, "commit", side_effect=SQLAlchemyError):
        response = client.post(
            "/db-students/",
            json={
                "name": "Test Student",
                "age": 25,
                "email":"test@gmail.com"
            }
        )

    assert response.status_code == 500
    assert response.json() == {
        "detail": "Internal server error"
    }
def test_update_student_database_error():
    create_response = client.post(
                "/db-students/",
                json={
                    "name": "Tony",
                    "age": 25,
                    "email":"tony@gmail.com"
                }
            )
    student_id = create_response.json()["id"]
    with patch.object(Session, "commit", side_effect=SQLAlchemyError):
        response = client.put(
                    f"/db-students/{student_id}",json={
                        "name": "Sudheer",
                        "age": 89,
                        "email":"sudheer@gmail.com"
                        }
                    )
    assert response.status_code==500
    assert response.json() == {
                "detail": "Internal server error"
            }

def test_delete_student_database_error():
    create_response = client.post(
                    "/db-students/",
                    json={
                        "name": "Ranveer",
                        "age": 56,
                        "email":"ranveer@gmail.com"
                    }
                )
    student_id = create_response.json()["id"]
    with patch.object(Session, "commit", side_effect=SQLAlchemyError):
        response = client.delete(f"/db-students/{student_id}")

    assert response.status_code == 500
    assert response.json() == {
            "detail": "Internal server error"
        }



        

    

      


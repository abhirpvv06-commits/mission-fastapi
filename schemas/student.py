from pydantic import BaseModel, Field, ConfigDict


class StudentCreate(BaseModel):
    name: str
    age: int = Field(ge=1)
    email: str | None = None

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "name": "Sohan",
                    "age": 20,
                    "email": "sohan@example.com"
                }
            ]
        }
    )


class StudentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    age: int
    email: str | None


class StudentUpdate(BaseModel):
    name: str
    age: int = Field(ge=1)
    email: str | None = None


class MessageResponse(BaseModel):
    message: str
from pydantic import BaseModel, ConfigDict, Field


class StudentCreate(BaseModel):
    name: str
    age: int=Field(ge=1)
    course: str
class StudentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    age: int
    course: str
class StudentUpdate(BaseModel):
    name: str
    age: int
    course: str
class MessageResponse(BaseModel):
    message: str
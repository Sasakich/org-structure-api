from datetime import date, datetime

from pydantic import BaseModel, Field


class EmployeeCreate(BaseModel):
    full_name: str = Field(
        min_length=1,
        max_length=200
    )

    position: str = Field(
        min_length=1,
        max_length=200
    )

    hired_at: date | None = None


class EmployeeRead(BaseModel):
    id: int
    department_id: int
    full_name: str
    position: str
    hired_at: date | None
    created_at: datetime

    model_config = {
        "from_attributes": True
    }
from __future__ import annotations

from datetime import datetime

from fastapi import HTTPException
from pydantic import BaseModel, Field

from app.models import Department
from app.schemas.employee import EmployeeRead


class DepartmentCreate(BaseModel):
    name: str = Field(
        min_length=1,
        max_length=200
    )

    parent_id: int | None = None


class DepartmentRead(BaseModel):
    id: int
    name: str
    parent_id: int | None
    created_at: datetime

    model_config = {
        "from_attributes": True
    }


class DepartmentTreeResponse(BaseModel):
    department: DepartmentRead

    employees: list[EmployeeRead]

    children: list["DepartmentTreeResponse"]

class DepartmentUpdate(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=200
    )

    parent_id: int | None = None


DepartmentTreeResponse.model_rebuild()
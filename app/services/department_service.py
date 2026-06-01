from fastapi import HTTPException

from app.models import Department
from app.schemas.department import DepartmentTreeResponse, DepartmentRead
from app.schemas.employee import EmployeeRead


def validate_parent(
    department: Department,
    new_parent: Department | None
):
    if new_parent is None:
        return

    if department.id == new_parent.id:
        raise HTTPException(
            status_code=409,
            detail="Department cannot be parent of itself"
        )

    current = new_parent

    while current is not None:

        if current.id == department.id:
            raise HTTPException(
                status_code=409,
                detail="Cycle detected"
            )

        current = current.parent

def build_department_tree(
    department: Department,
    depth: int,
    include_employees: bool
) -> DepartmentTreeResponse:

    children = []

    if depth > 0:
        children = [
            build_department_tree(
                child,
                depth - 1,
                include_employees
            )
            for child in department.children
        ]

    employee_items = (
        [
            EmployeeRead.model_validate(emp)
            for emp in sorted(
            department.employees,
            key=lambda e: e.full_name.lower()
        )
        ]
        if include_employees
        else []
    )

    return DepartmentTreeResponse(
        department=DepartmentRead.model_validate(department),
        employees=employee_items,
        children=children
    )
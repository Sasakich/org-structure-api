from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from sqlalchemy.orm import Session

from app.dependencies import get_db

from app.models.department import Department
from app.models.employee import Employee

from app.schemas.employee import (
    EmployeeCreate,
    EmployeeRead
)

from fastapi import Query
from app.schemas.department import (
    DepartmentCreate,
    DepartmentRead,
    DepartmentTreeResponse,
    DepartmentUpdate
)
from app.services.department_service import validate_parent, build_department_tree

router = APIRouter(
    prefix="/departments",
    tags=["Departments"]
)


@router.get(
    "/{department_id}",
    response_model=DepartmentTreeResponse
)
def get_department(
        department_id: int,
        depth: int = Query(
            default=1,
            ge=1,
            le=5
        ),
        include_employees: bool = True,
        db: Session = Depends(get_db)
):
    department: Department | None = db.get(
        Department,
        department_id
    )

    if department is None:
        raise HTTPException(
            status_code=404,
            detail="Department not found"
        )

    return build_department_tree(
        department,
        depth,
        include_employees
    )


@router.post(
    "/",
    response_model=DepartmentRead,
    status_code=201
)
def create_department(
        data: DepartmentCreate,
        db: Session = Depends(get_db)
):
    if data.parent_id is not None:

        parent: Department | None = db.get(
            Department,
            data.parent_id
        )

        if parent is None:
            raise HTTPException(
                status_code=404,
                detail="Parent department not found"
            )

    department = Department(
        name=data.name.strip(),
        parent_id=data.parent_id
    )

    db.add(department)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Department name already exists"
        )

    db.refresh(department)

    return department


@router.post(
    "/{department_id}/employees",
    response_model=EmployeeRead,
    status_code=201
)
def create_employee(
        department_id: int,
        data: EmployeeCreate,
        db: Session = Depends(get_db)
):
    department = db.get(
        Department,
        department_id
    )

    if department is None:
        raise HTTPException(
            status_code=404,
            detail="Department not found"
        )

    employee = Employee(
        department_id=department_id,
        full_name=data.full_name.strip(),
        position=data.position.strip(),
        hired_at=data.hired_at
    )

    db.add(employee)

    db.commit()

    db.refresh(employee)

    return employee





@router.patch(
    "/{department_id}",
    response_model=DepartmentRead
)
def update_department(
        department_id: int,
        data: DepartmentUpdate,
        db: Session = Depends(get_db)
):
    department: Department | None = db.get(
        Department,
        department_id
    )

    if department is None:
        raise HTTPException(
            status_code=404,
            detail="Department not found"
        )
    update_data = data.model_dump(
        exclude_unset=True
    )

    if "parent_id" in update_data:

        parent_id = update_data["parent_id"]

        if parent_id is None:
            department.parent_id = None

        else:
            parent: Department | None = db.get(
                Department,
                parent_id
            )

            if parent is None:
                raise HTTPException(
                    status_code=404,
                    detail="Parent department not found"
                )

            validate_parent(
                department,
                parent
            )

            department.parent_id = parent.id

    if data.name is not None:
        department.name = data.name.strip()

    try:
        db.commit()
    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Department name already exists"
        )

    db.refresh(department)

    return department


@router.delete(
    "/{department_id}",
    status_code=204
)
def delete_department(
        department_id: int,
        mode: str = Query(
            default="cascade",
            pattern="^(cascade|reassign)$"
        ),
        reassign_to_department_id: int | None = None,
        db: Session = Depends(get_db)
):
    department: Department | None = db.get(
        Department,
        department_id
    )

    if department is None:
        raise HTTPException(
            status_code=404,
            detail="Department not found"
        )

    if mode == "cascade":
        db.delete(department)
        db.commit()
        return

    if reassign_to_department_id is None:
        raise HTTPException(
            status_code=400,
            detail="reassign_to_department_id is required"
        )

    target_department: Department | None = db.get(
        Department,
        reassign_to_department_id
    )

    if target_department is None:
        raise HTTPException(
            status_code=404,
            detail="Target department not found"
        )

    if target_department.id == department.id:
        raise HTTPException(
            status_code=400,
            detail="Cannot reassign to the same department"
        )

    for employee in department.employees:
        employee.department_id = target_department.id

    db.delete(department)

    db.commit()

# Development helper endpoints:

@router.get(
    "",
    response_model=list[DepartmentRead]
)
def get_all_departments(
    db: Session = Depends(get_db)
):
    departments = db.query(Department).all()

    return departments

@router.delete(
    "",
    status_code=204
)
def delete_all_departments(
    db: Session = Depends(get_db)
):
    db.execute(
        text(
            "TRUNCATE TABLE employees, departments RESTART IDENTITY CASCADE"
        )
    )

    db.commit()
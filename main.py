from fastapi import FastAPI, HTTPException, status, Query
from pydantic import BaseModel, Field

app = FastAPI()

students = [
    {"id": 1, "code": "SV001", "name": "Nguyen Van A", "email": "a@gmail.com", "age": 20},
    {"id": 2, "code": "SV002", "name": "Tran Thi B", "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18}
]


class Student(BaseModel):
    code: str
    name: str = Field(..., min_length=1)
    email: str = Field(..., min_length=1)
    age: int = Field(..., gt=0)


@app.post("/students", tags=["Thêm học viên"], status_code=status.HTTP_201_CREATED)
def add_new_student(student: Student):
    for item in students:
        if item["code"] == student.code:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Mã học viên đã tồn tại"
            )

    new_student = {
        "id": len(students) + 1,
        "code": student.code,
        "name": student.name,
        "email": student.email,
        "age": student.age
    }

    students.append(new_student)

    return {
        "message": "Đã thêm học viên thành công",
        "data": new_student
    }


@app.get("/students", tags=["Danh sách học viên"], status_code=status.HTTP_200_OK)
def get_students(
    keyword: str | None = None,
    min_age: int | None = Query(None),
    max_age: int | None = Query(None)
):
    result = students

    if keyword:
        result = [
            item for item in result
            if keyword.lower() in item["name"].lower()
            or keyword.lower() in item["code"].lower()
            or keyword.lower() in item["email"].lower()
        ]

    if min_age is not None:
        result = [
            item for item in result
            if item["age"] >= min_age
        ]

    if max_age is not None:
        result = [
            item for item in result
            if item["age"] <= max_age
        ]

    return result


@app.get("/students/{student_id}", tags=["Chi tiết học viên"], status_code=status.HTTP_200_OK)
def get_student(student_id: int):
    find_student = next(
        (item for item in students if item["id"] == student_id),
        None
    )

    if find_student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )

    return find_student


@app.put("/students/{student_id}", tags=["Cập nhật học viên"], status_code=status.HTTP_200_OK)
def update_student(student_id: int, student: Student):
    find_student = next(
        (item for item in students if item["id"] == student_id),
        None
    )

    if find_student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )

    for item in students:
        if item["code"] == student.code and item["id"] != student_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Mã học viên đã tồn tại"
            )

    find_student["code"] = student.code
    find_student["name"] = student.name
    find_student["email"] = student.email
    find_student["age"] = student.age

    return {
        "message": "Cập nhật học viên thành công",
        "data": find_student
    }


@app.delete("/students/{student_id}", tags=["Xóa học viên"], status_code=status.HTTP_200_OK)
def delete_student(student_id: int):
    find_student = next(
        (item for item in students if item["id"] == student_id),
        None
    )

    if find_student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )

    students.remove(find_student)

    return {
        "message": "Xóa học viên thành công"
    }
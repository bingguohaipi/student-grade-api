from fastapi import FastAPI, HTTPException, Body
from pydantic import BaseModel
from typing import List, Dict, Optional

app = FastAPI()


class Student(BaseModel):
    id: int
    name: str
    age: int
    grade: Optional[str] = None
    scores: Optional[List[float]] = None  # 查询时附带，不写入存储


students: Dict[int, Student] = {}
scores: Dict[int, List[float]] = {}  # student_id -> 分数列表


def with_scores(stu: Student) -> Student:
    stu_scores = scores.get(stu.id)
    return stu.model_copy(update={"scores": stu_scores if stu_scores else None})


# 添加学生信息
@app.post("/students/", response_model=Student)
def add_student(student: Student):
    if student.id in students:
        raise HTTPException(status_code=400, detail="Student already exists.")
    students[student.id] = Student(
        id=student.id, name=student.name, age=student.age, grade=student.grade
    )
    return students[student.id]


# 查看所有学生信息
@app.get("/students/", response_model=List[Student])
def get_all_students():
    return [with_scores(stu) for stu in students.values()]


# 查询单个学生信息
@app.get("/students/{student_id}", response_model=Student)
def get_student(student_id: int):
    stu = students.get(student_id)
    if not stu:
        raise HTTPException(status_code=404, detail="Student not found.")
    return with_scores(stu)


# 修改学生信息
@app.put("/students/{student_id}", response_model=Student)
def update_student(student_id: int, student_update: Student):
    if student_id != student_update.id:
        raise HTTPException(status_code=400, detail="Student ID mismatch.")
    if student_id not in students:
        raise HTTPException(status_code=404, detail="Student not found.")
    students[student_id] = Student(
        id=student_update.id,
        name=student_update.name,
        age=student_update.age,
        grade=student_update.grade,
    )
    return with_scores(students[student_id])


# 删除学生信息
@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    if student_id not in students:
        raise HTTPException(status_code=404, detail="Student not found.")
    del students[student_id]
    scores.pop(student_id, None)
    return {"detail": "Student deleted."}


# 添加成绩，请求体直接传数字，例如：85.5
@app.post("/scores/{student_id}")
def add_score(student_id: int, score: float = Body(...)):
    if student_id not in students:
        raise HTTPException(status_code=404, detail="Student not found.")
    scores.setdefault(student_id, []).append(score)
    return {"score": score}


# 查询学生成绩
@app.get("/scores/{student_id}", response_model=List[float])
def get_scores(student_id: int):
    if student_id not in students:
        raise HTTPException(status_code=404, detail="Student not found.")
    return scores.get(student_id, [])


# 统计学生平均成绩
@app.get("/scores/{student_id}/average")
def get_average_score(student_id: int):
    if student_id not in students:
        raise HTTPException(status_code=404, detail="Student not found.")
    stu_scores = scores.get(student_id, [])
    if not stu_scores:
        return {"student_id": student_id, "average_score": None}
    avg = sum(stu_scores) / len(stu_scores)
    return {"student_id": student_id, "average_score": avg}

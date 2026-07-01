from fastapi import FastAPI, status, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Optional

students = [
    {"id": 1, "code": "SV001", "name": "Nguyen Van A", "email": "a@gmail.com", "age": 20},
    {"id": 2, "code": "SV002", "name": "Tran Thi B", "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18}
]

app = FastAPI()

class StudentCreateUpdate(BaseModel):
    code: str
    name: str = Field(..., min_length=1)
    email: str = Field(..., min_length=1)
    age: int = Field(..., gt=0)

@app.get('/students', tags=['Student'], status_code=status.HTTP_200_OK)
def get_students(
    keyword: Optional[str] = Query(None),
    min_age: Optional[int] = Query(None, gt=0),
    max_age: Optional[int] = Query(None, gt=0)
):
    filtered_students = students
    
    if keyword:
        kw = keyword.lower()
        filtered_students = [
            s for s in filtered_students 
            if kw in s['name'].lower() or kw in s['code'].lower() or kw in s['email'].lower()
        ]
        
    if min_age is not None:
        filtered_students = [s for s in filtered_students if s['age'] >= min_age]
        
    if max_age is not None:
        filtered_students = [s for s in filtered_students if s['age'] <= max_age]
        
    return {
        'status': 'success',
        'message': 'Lấy danh sách học viên thành công',
        'data': filtered_students
    }

@app.get('/students/{student_id}', tags=['Student'], status_code=status.HTTP_200_OK)
def get_student_by_id(student_id: int):
    for student in students:
        if student['id'] == student_id:
            return {
                'status': 'success',
                'message': 'Lấy chi tiết học viên thành công',
                'data': student
            }
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Student not found')

@app.post('/students', tags=['Student'], status_code=status.HTTP_201_CREATED)
def create_student(student_s: StudentCreateUpdate):
    for student in students:
        if student['code'] == student_s.code:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail='Mã học viên đã tồn tại'
            )
            
    new_id = max([s['id'] for s in students]) + 1 if students else 1
    new_student = {
        'id': new_id,
        'code': student_s.code,
        'name': student_s.name,
        'email': student_s.email,
        'age': student_s.age
    }
    students.append(new_student)
    return {
        'status': 'success',
        'message': 'Thêm học viên thành công',
        'data': new_student
    }

@app.put('/students/{student_id}', tags=['Student'], status_code=status.HTTP_200_OK)
def update_student(student_id: int, student_s: StudentCreateUpdate):
    target_student = None
    for student in students:
        if student['id'] == student_id:
            target_student = student
            break
            
    if not target_student:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Student not found')
        
    for student in students:
        if student['code'] == student_s.code and student['id'] != student_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail='Mã học viên đã tồn tại ở một học viên khác'
            )
            
    target_student['code'] = student_s.code
    target_student['name'] = student_s.name
    target_student['email'] = student_s.email
    target_student['age'] = student_s.age
    
    return {
        'status': 'success',
        'message': 'Cập nhật thông tin học viên thành công',
        'data': target_student
    }

@app.delete('/students/{student_id}', tags=['Student'], status_code=status.HTTP_200_OK)
def delete_student(student_id: int):
    global students
    for student in students:
        if student['id'] == student_id:
            students.remove(student)
            return {
                'status': 'success',
                'message': 'Xóa học viên thành công'
            }
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Student not found')
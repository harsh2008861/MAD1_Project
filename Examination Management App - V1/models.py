# importing the flask sqlalchemy from the flask_sqlalchemy extension 
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import IntegrityError
from datetime import datetime,date,time

# creating the database object 
db = SQLAlchemy()

# creating the admin credentials table 
class Admin(db.Model):
    __tablename__ = "admin_details"
    user_id = db.Column(db.String(20),primary_key=True)
    password = db.Column(db.String(20), nullable=False, unique=True)






# Examiner table 
class Examiner(db.Model):
    __tablename__ = "examiners"
    id = db.Column(db.Integer, db.Identity(start=7000, increment=1), primary_key=True)
    name = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(30), nullable=False, unique=True)
    department = db.Column(db.String(10))
    status = db.Column(db.String(8), default='DEACTIVE')
    username = db.Column(db.String(30), nullable=False, unique=True)
    password = db.Column(db.String(30), nullable=False)






# Student's information section 

class Student(db.Model):
    __tablename__ = 'students'
    id = db.Column(db.Integer, db.Identity(start=1000, increment=1), primary_key=True)
    course = db.Column(db.String(5), nullable=False)
    name = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(30), nullable=False, unique=True)
    number = db.Column(db.String(10), nullable=False, unique=True)
    username = db.Column(db.String(30), nullable=False, unique=True)
    password = db.Column(db.String(30), nullable=False)
    status = db.Column(db.String(8), default='DEACTIVE', nullable=False)




# COurse Model 
class Course(db.Model):
    __tablename__ = 'courses'
    id = db.Column(db.Integer ,db.Identity(start=9000, increment=1), primary_key=True)
    code = db.Column(db.String(5), nullable=False, unique=True)
    name = db.Column(db.String(20), nullable=False, unique=True)
    description = db.Column(db.String(50),default="null", nullable=True)
    status = db.Column(db.String(8), default='ACTIVE',nullable=False)

# # Examination model 
class Examination(db.Model):
    __tablename__ = 'exams'
    id = db.Column(db.Integer, db.Identity(start=3000, increment=1), primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=True)
    name = db.Column(db.String(20), nullable=False, unique=True)
    type = db.Column(db.String(10), nullable=False)
    duration = db.Column(db.String(5), default='1hrs')
    max_mark = db.Column(db.Integer, default=100)
    slot_creation_start = db.Column(db.Date,nullable=True)
    slot_creation_end = db.Column(db.Date, nullable=True)
    slot_booking_start = db.Column(db.Date, nullable=True)
    slot_booking_end = db.Column(db.Date, nullable=True)
    status = db.Column(db.String(20), default='Draft')
    exam_date = db.Column(db.Date, nullable=False)
    examiner_id = db.Column(db.Integer, db.ForeignKey("examiners.id"), nullable=True)

    

# Exam_Rubriks 
class Exam_Rub(db.Model):
    __tablename__ = 'examination_rubirks'
    id = db.Column(db.Integer, db.Identity(start=8000, increment=1), primary_key=True)
    exam_id = db.Column(db.Integer, db.ForeignKey('exams.id'), nullable=True)
    cri_name = db.Column(db.String(20), nullable=True)
    max_mark = db.Column(db.Integer, nullable=False)
    weitage = db.Column(db.Integer, nullable=True)
    description = db.Column(db.String(30), nullable=True)




# Exam slot booking model
class Exam_slot(db.Model):
    __tablename__ = 'exam_slot'
    id = db.Column(db.Integer, db.Identity(start=5000, increment=1), primary_key=True)
    exam_id = db.Column(db.Integer, db.ForeignKey('exams.id'),nullable=False)
    examiner_id = db.Column(db.Integer, db.ForeignKey('examiners.id'),nullable=False)
    exam_date = db.Column(db.Date, db.ForeignKey("exams.exam_date"), nullable=False)
    start_time = db.Column(db.Time)
    end_time = db.Column(db.Time)
    max_capacity = db.Column(db.Integer, default=100)
    available_seat = db.Column(db.Integer, default=100)
    status = db.Column(db.String(20), default="Booking Open")


# Booking by student
class Booking(db.Model):
    __tablename__= 'bookings'
    id = db.Column(db.Integer, db.Identity(start=6000, increment=1),primary_key=True)
    student_id = db.Column(db.Integer,  db.ForeignKey("students.id"), nullable=False)
    slot_id = db.Column(db.Integer,  db.ForeignKey("exam_slot.id"), nullable=False)
    booking_date = db.Column(db.Date, default='datetime.datetime.utcnow()')
    status = db.Column(db.String(10), default='Pending')
    marks = db.Column(db.Integer, nullable=True)
    remarks = db.Column(db.String(100), nullable=True)
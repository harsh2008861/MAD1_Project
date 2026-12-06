# importing the flask sqlalchemy from the flask_sqlalchemy extension 
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime 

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
    status = db.Column(db.String(8), default='ACTIVE')
    username = db.Column(db.String(30), nullable=False, unique=True)
    password = db.Column(db.String(30), nullable=False)





































# Student's information section 

class Student(db.Model):
    __tablename__ = 'students'
    id = db.Column(db.Integer, db.Identity(start=1000, increment=1), primary_key=True)
    course = db.Column(db.String(5))
    name = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(30), nullable=False, unique=True)
    number = db.Column(db.String(10), nullable=False, unique=True)
    username = db.Column(db.String(30), nullable=False, unique=True)
    password = db.Column(db.String(30), nullable=False)
    status = db.Column(db.String(8), default='ACTIVE', nullable=False)



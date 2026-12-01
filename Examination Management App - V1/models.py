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




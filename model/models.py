from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import ForeignKey
from sqlalchemy.orm import relationship

db = SQLAlchemy()


class User(db.Model):
    Id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.Text, nullable=False, unique=True)
    password = db.Column(db.Text, nullable=False)
    role = db.Column(db.Text, nullable=False)
    course = db.Column(db.Integer, ForeignKey("course.Id"))

    courses = relationship("Course", back_populates="users", lazy="joined")


class Course(db.Model):
    Id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.Text, nullable=False)
    code = db.Column(db.Text, nullable=False)

    users = relationship("User", back_populates="courses", lazy="joined")
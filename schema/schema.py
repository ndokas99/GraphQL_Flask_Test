import jwt
from config.config import config

from graphene import Schema, Mutation, ObjectType, String, Int, Field, List, Boolean
from graphql.error import GraphQLError
from model.models import db, User, Course
from utils.utils import admin_user_only, ph


class UserObject(ObjectType):
    Id = Int()
    username = String()
    role = String()
    course = Int()


class CourseObject(ObjectType):
    Id = Int()
    name = String()
    code = String()
    users = List(UserObject)


class Query(ObjectType):
    get_users = List(UserObject)
    get_user = Field(UserObject, user_id=Int())
    get_courses = List(CourseObject)
    get_course = Field(CourseObject, cs_id=Int())

    @staticmethod
    def resolve_get_users(root, info):
        return User.query.all()

    @staticmethod
    def resolve_get_user(root, info, user_id):
        return User.query.filter_by(Id=user_id).first()

    @staticmethod
    def resolve_get_courses(root, info):
        return Course.query.all()

    @staticmethod
    def resolve_get_course(root, info, cs_id):
        return Course.query.filter_by(Id=cs_id).first()


class CreateUser(Mutation):
    class Arguments:
        username = String()
        password = String()
        role = String()
        course = Int()

    user = Field(UserObject)

    @staticmethod
    @admin_user_only
    def mutate(root, info, username, password, role, course):
        user = User(username=username, password=ph.hash(password), role=role, course=course)
        db.session.add(user)
        db.session.commit()

        return CreateUser(user=user)


class DeleteUser(Mutation):
    class Arguments:
        user_id = Int()

    success = Boolean()

    @staticmethod
    def mutate(root, info, user_id):
        user = User.query.filter_by(Id=user_id).first()
        if user:
            db.session.delete(user)
            db.session.commit()
        else:
            raise Exception("User not found!!")
        return DeleteUser(success=True)


class CreateCourse(Mutation):
    class Arguments:
        name = String()
        code = String()

    course = Field(CourseObject)

    @staticmethod
    def mutate(root, info, name, code):
        course = Course(name=name, code=code)
        db.session.add(course)
        db.session.commit()

        return CreateCourse(course=course)


class DeleteCourse(Mutation):
    class Arguments:
        Id = Int()

    success = Boolean()

    @staticmethod
    def mutate(root, info, Id):
        course = Course.query.filter_by(Id=Id).first()
        if course:
            db.session.delete(course)
            db.session.commit()
        else:
            raise GraphQLError("Course not found!!")
        return DeleteCourse(success=True)


class LoginUser(Mutation):
    class Arguments:
        username = String()
        password = String()

    token = String()

    @staticmethod
    def mutate(root, info, username, password):
        user = User.query.filter_by(username=username).first()

        if not user or not ph.verify(user.password, password):
            raise GraphQLError("Unmatching details")

        token = jwt.encode(
            payload={'username': username}, key=config.get('SECRET_KEY'), algorithm="HS256"
        )

        return LoginUser(token=token)


class Mutations(ObjectType):
    create_user = CreateUser.Field()
    delete_user = DeleteUser.Field()
    create_course = CreateCourse.Field()
    delete_course = DeleteCourse.Field()
    login_user = LoginUser.Field()


schema = Schema(query=Query, mutation=Mutations)

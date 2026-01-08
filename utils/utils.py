from functools import wraps

import jwt
from graphql import GraphQLError
from config.config import config
from model.models import User

from argon2 import PasswordHasher
ph = PasswordHasher()


def get_authenticate_user(context):
    try:
        auth_header = context.json.get('variables').get('Authorization')
    except AttributeError:
        raise GraphQLError('Authorization headers not found')

    if auth_header:
        token = auth_header.split(" ")[1]
        try:
            payload = jwt.decode(token, key=config.get('SECRET_KEY'), algorithms=['HS256'])
            creator = User.query.filter_by(username=payload['username']).first()

            if not creator:
                raise GraphQLError('User profile not found!!')

            return creator

        except jwt.InvalidTokenError:
            raise jwt.InvalidTokenError('Invalid token')
    else:
        raise GraphQLError("Authorization token not found !!")


def admin_user_only(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if kwargs['role'] == "teacher":
            info = args[1]
            user = get_authenticate_user(info.context)

            if user.role != "teacher":
                raise GraphQLError('User not authorized!!')

        return func(*args, **kwargs)

    return wrapper
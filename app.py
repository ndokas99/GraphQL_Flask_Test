from flask import Flask
from flask_graphql import GraphQLView
from graphql import print_schema
from schema.schema import schema
from model.models import db, User, Course

from config.config import config
from utils.utils import ph

app = Flask(__name__)

app.config.update(config)

db.init_app(app)

app.add_url_rule(
    '/graphql',
    view_func=GraphQLView.as_view(
        'graphql',
        schema=schema,
        graphiql=True  # Enables the in-browser UI for testing
    )
)


def create_db():
    db.drop_all()
    db.create_all()

    users = [
        {"Id": 1, "username": "ndokask", "password": 'ndokask', 'role': 'teacher', "course": 1},
        {"Id": 2, "username": "nyonif", "password": 'nyonif', 'role': 'teacher', "course": 2},
        {"Id": 3, "username": "chimombes", "password": 'chimombes', 'role': 'student', "course": 1},
        {"Id": 4, "username": "vafanal", "password": 'vafanal', 'role': 'student', "course": 2},
    ]

    courses = [
        {"Id": 1, "name": "Fundamental Maths", "code": "CS101"},
        {"Id": 2, "name": "Discrete Maths", "code": "CS102"},
    ]

    for user in users:
        user['password'] = ph.hash(user['password'])
        db.session.add(User(**user))
    db.session.commit()

    for course in courses:
        db.session.add(Course(**course))
    db.session.commit()


if __name__ == '__main__':
    with open("schema/schema.graphql", "w") as f:
        f.write(
            print_schema(schema)
        )

    with app.app_context():
        create_db()
        app.debug = True
        app.run()

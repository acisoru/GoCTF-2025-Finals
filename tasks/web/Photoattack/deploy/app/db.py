from datetime import datetime

import databases
import ormar
import sqlalchemy

database = databases.Database("sqlite:///db.sqlite")
metadata = sqlalchemy.MetaData()


class User(ormar.Model):
    ormar_config = ormar.OrmarConfig(
        database=database,
        metadata=metadata,
        tablename='users'
    )

    id: int = ormar.Integer(primary_key=True)
    username: str = ormar.String(max_length=128, unique=True, nullable=False)
    password: str = ormar.String(max_length=128, nullable=False)


class Image(ormar.Model):
    ormar_config = ormar.OrmarConfig(
        database=database,
        metadata=metadata,
        tablename='images'
    )

    id: int = ormar.Integer(primary_key=True)
    filename: str = ormar.String(max_length=255, nullable=False)
    original_name: str = ormar.String(max_length=255, nullable=False)
    upload_date: datetime = ormar.DateTime(default=datetime.utcnow)
    user: User = ormar.ForeignKey(User)


engine = sqlalchemy.create_engine("sqlite:///db.sqlite")
metadata.create_all(engine)

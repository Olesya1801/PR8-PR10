from sqlalchemy import create_engine
from sqlalchemy.orm import Session


class DBSettings:
    @staticmethod
    def get_session():
        engine = create_engine(
            "postgresql+psycopg2://postgres:Iloveyou228*@localhost:5433/testtest"
        )
        return Session(bind=engine)
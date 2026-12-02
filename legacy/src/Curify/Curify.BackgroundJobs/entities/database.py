from contextlib import contextmanager
from sqlmodel import create_engine, Session
from entities.config import connection_string

engine = create_engine(connection_string, echo=True)

@contextmanager
def get_session():
    with Session(engine) as session:
        try:
            print("------------------------")
            yield session
            session.commit()
        except Exception as e:
            print(e)
            session.rollback()
            raise e
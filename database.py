from sqlalchemy import create_engine,String
from sqlalchemy.orm import sessionmaker,Mapped,mapped_column
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()
DATABASE_URL = "sqlite:///database.db"
engine = create_engine(url=DATABASE_URL)
sessionLocal = sessionmaker(bind=engine, autoflush=False)


def get_db():
    db = sessionLocal()
    try:
        yield db
    finally:
        db.close()


class Todo(Base):
    __tablename__="todos"
    id:Mapped[int]=mapped_column(primary_key=True)
    content:Mapped[str]=mapped_column(String(30),nullable=False)


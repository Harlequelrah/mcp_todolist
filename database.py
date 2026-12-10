from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import String, select
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from mcp.server.mcpserver.exceptions import ToolError

Base = declarative_base()
DATABASE_URL = "sqlite+aiosqlite:///database.db"
engine = create_async_engine(url=DATABASE_URL)
AsyncSessionLocal = async_sessionmaker(bind=engine, autoflush=False)


class Todo(Base):
    __tablename__ = "todos"
    id: Mapped[int] = mapped_column(primary_key=True)
    content: Mapped[str] = mapped_column(String(30), nullable=False)


class TodoModel(BaseModel):
    id: int
    content: str
    model_config = ConfigDict(from_attributes=True)


async def create_database():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def db_read_todo(
    session: AsyncSession,
    todo_id: int = Field(description="Identifiant of the todo"),
):
    stmt = select(Todo).where(Todo.id == todo_id)
    result = await session.scalars(stmt)
    todo = result.one_or_none()
    if todo:
        return todo
    else:
        raise ToolError(f"todo with id {todo_id} not found")

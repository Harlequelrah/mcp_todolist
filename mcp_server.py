from contextlib import asynccontextmanager
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import Field
from database import (
    Todo,
    AsyncSessionLocal,
    create_database,
    engine,
    db_read_todo,
    TodoModel,
)
from sqlalchemy import select


@asynccontextmanager
async def lifespan(server: MCPServer):
    await create_database()
    yield
    await engine.dispose()


mcp = MCPServer("TodolistMCP", lifespan=lifespan)


@mcp.tool(name="create_todo", description="Create a todo")
async def create_todo(
    content: str = Field(description="the content of the todo"),
):
    async with AsyncSessionLocal() as session:
        try:
            todo = Todo(content=content)
            session.add(todo)
            await session.commit()
            await session.refresh(todo)
            return f"todo n°{todo.id} was created successfully"
        finally:
            pass


@mcp.tool(name="read_todo_content", description="read a todo content")
async def read_todo(todo_id: int = Field(description="Identifiant of the todo")):
    async with AsyncSessionLocal() as db:
        todo = await db_read_todo(todo_id=todo_id, db=db)
        return todo.content


@mcp.tool(name="edit_todo", description="edit a todo")
async def edit_todo(
    todo_id: int = Field(description="Identifiant of the todo"),
    content: str = Field(description="the content of the todo"),
):
    async with AsyncSessionLocal() as db:
        todo = await db_read_todo(todo_id=todo_id, db=db)
        todo.content = content
        await db.commit()
        await db.refresh(todo)
        return f"todo n°{todo_id} updated"


@mcp.tool(name="delete_todo", description="delete a todo")
async def delete_todo(todo_id: int = Field(description="Identifiant of the todo")):
    async with AsyncSessionLocal() as db:
        todo = await db_read_todo(todo_id=todo_id, db=db)
        await db.delete(todo)
        await db.commit()
    return f"todo n°{todo_id} deleted"


@mcp.tool(name="read_all_todo", description="read all todo")
async def read_all_todo() -> list[TodoModel]:
    async with AsyncSessionLocal() as db:
        stmt = select(Todo)
        result = await db.scalars(stmt)
        todos = [TodoModel.model_validate(todo) for todo in result]
        return todos


if __name__ == "__main__":
    mcp.run(transport="streamable-http", port=8000, host="0.0.0.0")

from contextlib import asynccontextmanager
from mcp.server import MCPServer
from mcp.server.mcpserver.prompts import base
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


@mcp.tool(name="read_todo", description="read a todo content")
async def read_todo(todo_id: int = Field(description="Identifiant of the todo")):
    async with AsyncSessionLocal() as session:
        todo = await db_read_todo(todo_id=todo_id, session=session)
        return todo.content


@mcp.tool(name="edit_todo", description="edit a todo")
async def edit_todo(
    todo_id: int = Field(description="Identifiant of the todo"),
    content: str = Field(description="the content of the todo"),
):
    async with AsyncSessionLocal() as session:
        todo = await db_read_todo(todo_id=todo_id, session=session)
        todo.content = content
        await session.commit()
        await session.refresh(todo)
        return f"todo n°{todo_id} updated"


@mcp.tool(name="delete_todo", description="delete a todo")
async def delete_todo(todo_id: int = Field(description="Identifiant of the todo")):
    async with AsyncSessionLocal() as session:
        todo = await db_read_todo(todo_id=todo_id, session=session)
        await session.delete(todo)
        await session.commit()
    return f"todo n°{todo_id} deleted"


@mcp.tool(name="read_all_todos", description="read all todos")
async def read_all_todo() -> list[TodoModel]:
    async with AsyncSessionLocal() as session:
        stmt = select(Todo)
        result = await session.scalars(stmt)
        todos = [TodoModel.model_validate(todo) for todo in result]
        return todos


@mcp.prompt(name="plan-todos", description="Retrieve of the todos as a plan ")
def plan_todos() -> list[base.Message]:
    prompt = """
    Your goal is to retrive all the todos with the tool reall_all_todo and to list them as  plan steps by steps for me.
    """
    return [base.UserMessage(prompt)]


@mcp.prompt(name="format-todo", description="format my todo content")
def format_todo(
    todo_id: int = Field(description="ID of the todo"),
) -> list[base.Message]:
    prompt = f"""Follow these exact steps:
1. Call the MCP tool `read_todo` with `todo_id={todo_id}`.
2. Reformat the retrieved content in a more professional way.
3. Call the MCP tool `edit_todo` to edit the todo with the formatted content.
4. Return the reformatted text in your reply."""
    return [base.UserMessage(prompt)]


@mcp.resource(
    uri="todo://todos/ids",
    description="allow to retrive all the todos's id",
    mime_type="application/json",
)
async def list_ids() -> list[int]:
    async with AsyncSessionLocal() as session:
        stmt = select(Todo.id)
        result = await session.scalars(stmt)
        return [int(i) for i in result]


@mcp.resource(
    uri="todo://todos/content",
    description="allow to retrive all the todos's content",
    mime_type="application/json",
)
async def list_content() -> list[str]:
    async with AsyncSessionLocal() as session:
        stmt = select(Todo.content)
        result = await session.scalars(stmt)
        return [str(i) for i in result]


@mcp.resource(
    uri="todos://todo/{todo_id}", description="get a todo", mime_type="application/json"
)
async def get_todo(todo_id: int = Field(description="the id of todo")) -> TodoModel:
    async with AsyncSessionLocal() as session:
        todo = await db_read_todo(todo_id=todo_id, session=session)
        return TodoModel.model_validate(todo)


@mcp.resource(
    uri="todos://todo/content/{todo_id}",
    description="get a todo content",
    mime_type="text/plain",
)
async def get_todo_content(todo_id: int = Field(description="the id of todo")) -> str:
    async with AsyncSessionLocal() as session:
        todo = await db_read_todo(todo_id=todo_id, session=session)
        return TodoModel.model_validate(todo).content


if __name__ == "__main__":
    mcp.run()
    # mcp.run(transport="streamable-http", port=8000, host="0.0.0.0")

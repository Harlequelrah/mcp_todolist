from contextlib import asynccontextmanager

from mcp.server import MCPServer
from pydantic import Field
from database import Todo, AsyncSessionLocal, create_database, engine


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

import asyncio
from dotenv import load_dotenv
from fastmcp.client.transports import StdioTransport
from pydantic_ai import Agent
from pydantic_ai.mcp import MCPToolset
from utils import print_tool_calls

# Charge le .env dans os.environ avant l'appel à Anthropic
load_dotenv()

server = MCPToolset(
    StdioTransport(command="uv", args=["run", "python", "mcp_server.py"])
)

agent = Agent(
    "anthropic:claude-haiku-4-5",
    toolsets=[server],
)


async def main():
    async with agent:
        result = await agent.run("supprime le dernier todo ")
        print_tool_calls(result)
        print("Réponse finale :\n", result.output)


asyncio.run(main())

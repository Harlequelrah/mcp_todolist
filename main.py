def main():
    print("Hello from mcp-todolist!")


from mcp_server import mcp
# import asyncio

# @dataclass
if __name__ == "__main__":
    main()
    # asyncio.run(create_database())
    mcp.run(transport="stdio")

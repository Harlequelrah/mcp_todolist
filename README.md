# MCP Todolist

Un serveur MCP pour une application de todo list pour s'entrainer.

# Installation

## Installer les dépendances

```cmd
   uv sync
```

# Utilisation

### dev

```cmd
   uv run mcp dev mcp_server.py
```

### run the server

```cmd
uv run python  mcp_server.py
```

### run the projet test

```cmd
uv run main.py
```

# Notes

J'ai fais des tests avec :

- Le dev inspector : Connexion , Tools , Prompts , Resource list , Resource template
- un Agent dans le main.py : Connexion Tools
- Open WebUI : Connexion , Tools
- Claude Desktop : Connexion , Tools , Prompts , Ressource list
- Chat Gpt : Connextion , Tools
- Github Copilot (Vscode) : Connexion , Tools

Au final j'ai pu développer un petit serveur mcp et l'exposer à des llms pour voir s'ils utilisent les bons outils et tester l'utilisation de prompts et ressources .

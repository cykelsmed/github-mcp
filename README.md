# GitHub MCP Server

Simpel MCP-server til at læse og skrive filer i GitHub repos.

## Installation

1. **Opret mappe og kopier filer:**
   ```bash
   mkdir -p ~/mcp-servers/github-mcp
   cd ~/mcp-servers/github-mcp
   # Kopier github_mcp.py og requirements.txt hertil
   ```

2. **Opret virtual environment og installer dependencies:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Opret GitHub Personal Access Token:**
   - Gå til https://github.com/settings/tokens
   - Klik "Generate new token (classic)"
   - Giv den et navn (f.eks. "MCP Server")
   - Vælg scopes: `repo` (fuld adgang til private repos)
   - Kopier token

4. **Tilføj til Claude Desktop config:**

   På Mac: `~/Library/Application Support/Claude/claude_desktop_config.json`
   
   ```json
   {
     "mcpServers": {
       "github-mcp": {
         "command": "/Users/DIT_BRUGERNAVN/mcp-servers/github-mcp/venv/bin/python",
         "args": ["/Users/DIT_BRUGERNAVN/mcp-servers/github-mcp/github_mcp.py"],
         "env": {
           "GITHUB_TOKEN": "ghp_din_token_her"
         }
       }
     }
   }
   ```

5. **Genstart Claude Desktop**

## Brug

Serveren giver tre tools:

- `github_read_file` - Læs en fil fra et repo
- `github_write_file` - Opret eller opdater en fil
- `github_list_files` - List filer i en mappe

### Eksempler

**Læs projektstatus:**
> "Læs km24/segmentering.md fra cykelsmed/project_tracker"

**Opdater status:**
> "Opdater km24/segmentering.md med ny status"

**Se alle filer:**
> "List alle filer i project_tracker repoet"

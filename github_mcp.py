"""
GitHub MCP Server - Læs og skriv filer i GitHub repos.

Simpel MCP-server til projekt-tracker workflow.
"""

import os
import json
import base64
from typing import Optional
from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, Field, ConfigDict
import httpx

# Server initialization
mcp = FastMCP("github_mcp")

# Configuration
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")
BASE_URL = "https://api.github.com"


def get_headers():
    """Get headers for GitHub API requests."""
    if not GITHUB_TOKEN:
        raise ValueError("GITHUB_TOKEN environment variable not set")
    return {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28"
    }


# Input models
class ReadFileInput(BaseModel):
    """Input for reading a file from GitHub."""
    model_config = ConfigDict(str_strip_whitespace=True)
    
    owner: str = Field(..., description="Repository owner (e.g., 'cykelsmed')")
    repo: str = Field(..., description="Repository name (e.g., 'project_tracker')")
    path: str = Field(..., description="File path (e.g., 'km24/segmentering.md')")
    branch: str = Field(default="main", description="Branch name")


class WriteFileInput(BaseModel):
    """Input for writing/updating a file in GitHub."""
    model_config = ConfigDict(str_strip_whitespace=True)
    
    owner: str = Field(..., description="Repository owner")
    repo: str = Field(..., description="Repository name")
    path: str = Field(..., description="File path")
    content: str = Field(..., description="File content to write")
    message: str = Field(..., description="Commit message")
    branch: str = Field(default="main", description="Branch name")


class ListFilesInput(BaseModel):
    """Input for listing files in a directory."""
    model_config = ConfigDict(str_strip_whitespace=True)
    
    owner: str = Field(..., description="Repository owner")
    repo: str = Field(..., description="Repository name")
    path: str = Field(default="", description="Directory path (empty for root)")
    branch: str = Field(default="main", description="Branch name")


# Tools
@mcp.tool(
    name="github_read_file",
    annotations={
        "title": "Read file from GitHub",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True
    }
)
async def github_read_file(params: ReadFileInput) -> str:
    """Read a file from a GitHub repository.
    
    Returns the file content as text.
    """
    url = f"{BASE_URL}/repos/{params.owner}/{params.repo}/contents/{params.path}"
    
    async with httpx.AsyncClient() as client:
        response = await client.get(
            url,
            headers=get_headers(),
            params={"ref": params.branch}
        )
        
        if response.status_code == 404:
            return f"Error: File not found: {params.path}"
        
        response.raise_for_status()
        data = response.json()
        
        if data.get("type") != "file":
            return f"Error: Path is not a file: {params.path}"
        
        # Decode base64 content
        content = base64.b64decode(data["content"]).decode("utf-8")
        return content


@mcp.tool(
    name="github_write_file",
    annotations={
        "title": "Write file to GitHub",
        "readOnlyHint": False,
        "destructiveHint": False,
        "idempotentHint": False,
        "openWorldHint": True
    }
)
async def github_write_file(params: WriteFileInput) -> str:
    """Create or update a file in a GitHub repository.
    
    If the file exists, it will be updated. If not, it will be created.
    Returns confirmation message.
    """
    url = f"{BASE_URL}/repos/{params.owner}/{params.repo}/contents/{params.path}"
    
    async with httpx.AsyncClient() as client:
        # First, try to get existing file to get its SHA
        existing_response = await client.get(
            url,
            headers=get_headers(),
            params={"ref": params.branch}
        )
        
        sha = None
        if existing_response.status_code == 200:
            sha = existing_response.json().get("sha")
        
        # Prepare request body
        body = {
            "message": params.message,
            "content": base64.b64encode(params.content.encode("utf-8")).decode("utf-8"),
            "branch": params.branch
        }
        
        if sha:
            body["sha"] = sha
        
        # Create or update file
        response = await client.put(
            url,
            headers=get_headers(),
            json=body
        )
        
        response.raise_for_status()
        data = response.json()
        
        action = "Updated" if sha else "Created"
        return f"{action} file: {params.path}\nCommit: {data['commit']['sha'][:7]}"


@mcp.tool(
    name="github_list_files",
    annotations={
        "title": "List files in GitHub directory",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True
    }
)
async def github_list_files(params: ListFilesInput) -> str:
    """List files and directories in a GitHub repository path.
    
    Returns a formatted list of files and directories.
    """
    url = f"{BASE_URL}/repos/{params.owner}/{params.repo}/contents/{params.path}"
    
    async with httpx.AsyncClient() as client:
        response = await client.get(
            url,
            headers=get_headers(),
            params={"ref": params.branch}
        )
        
        if response.status_code == 404:
            return f"Error: Path not found: {params.path or '/'}"
        
        response.raise_for_status()
        data = response.json()
        
        if not isinstance(data, list):
            return f"Error: Path is a file, not a directory: {params.path}"
        
        # Format output
        lines = []
        for item in sorted(data, key=lambda x: (x["type"] != "dir", x["name"])):
            icon = "📁" if item["type"] == "dir" else "📄"
            lines.append(f"{icon} {item['name']}")
        
        return "\n".join(lines) if lines else "Empty directory"


if __name__ == "__main__":
    mcp.run()

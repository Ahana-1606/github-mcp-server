# GitHub MCP Server

A Python-based **Model Context Protocol (MCP) server** that connects AI applications to the GitHub REST API. It allows AI assistants to retrieve GitHub repository information through standardized MCP tools.

## Overview

This project demonstrates how to build an MCP server using Python and integrate it with the GitHub REST API.

The server authenticates using a GitHub Personal Access Token and exposes repository-related functionality as MCP tools.

## Features

- **Repository Listing:** Retrieve repositories accessible to the authenticated GitHub account.
- **Repository Details:** Fetch information about a specific repository.
- **Pagination:** Retrieve up to 500 repositories across multiple API requests.
- **Input Validation:** Validate repository parameters and request limits.
- **Error Handling:** Handle API errors, connection failures, and request timeouts.
- **Logging:** Track API requests, successful operations, and failures.
- **Secure Configuration:** Store GitHub credentials in environment variables.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| MCP SDK | Build the MCP server |
| HTTPX | Communicate with GitHub REST API |
| python-dotenv | Load environment variables |
| GitHub REST API | Retrieve repository information |
| MCP Inspector | Test and debug MCP tools |

## Project Structure

```text
github-mcp-server/
│
├── src/
│   └── server.py
│
├── .env
├── .gitignore
├── requirements.txt
├── README.md
└── venv/
```

Note: `.env` and `venv/` are local development files and are excluded from Git.

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/github-mcp-server.git
cd github-mcp-server
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GITHUB_TOKEN=your_github_personal_access_token
```

Use a GitHub Personal Access Token with the minimum permissions required for your repositories.

**Important:** Never commit your `.env` file or expose your GitHub token.

### 5. Run the MCP server

```bash
python src/server.py
```

The server uses STDIO transport to communicate with MCP clients.

## Available MCP Tools

### 1. `list_my_repositories`

Retrieves repositories accessible to the authenticated GitHub account.

**Input:**

```json
{
  "limit": 10
}
```

- Accepts a limit between 1 and 500.
- Uses pagination to fetch results in batches.
- Returns repository names, descriptions, URLs, and visibility.

### 2. `get_repository`

Retrieves details about a specific GitHub repository.

**Input:**

```json
{
  "owner": "OWNER_NAME",
  "repo": "REPOSITORY_NAME"
}
```

**Returns:**
- Repository name
- Full repository name
- Description
- Stars
- Forks
- Primary programming language
- Repository URL

## Testing with MCP Inspector

Launch the server using MCP Inspector:

```bash
npx -y @modelcontextprotocol/inspector python src/server.py
```

Alternatively, use your virtual environment's Python executable.

Open the Inspector interface and test the available tools.

## Error Handling and Logging

The server includes handling for:

- Missing GitHub credentials
- Invalid input parameters
- HTTP errors returned by GitHub
- Request timeouts
- Network connection failures

Logging provides timestamps, request information, and error details for debugging.

## Current Limitations

- Currently supports read-only repository operations.
- Does not yet support creating or modifying repositories.
- Does not yet provide issue, pull request, branch, or commit management.
- Automated testing and CI/CD are planned improvements.

## Future Enhancements

- Issue and pull request management
- Commit history and branch exploration
- Repository health analysis
- File and directory inspection
- Automated testing with pytest
- Docker support
- Integration with AI applications

## Learning Objectives

This project explores:

- Model Context Protocol architecture
- Building MCP servers using Python
- Integrating external REST APIs
- Authentication and environment variable management
- API pagination and error handling
- Logging and debugging

## License

This project is currently available for educational and personal development purposes. A formal open-source license can be added separately.

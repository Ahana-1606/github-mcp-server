
import os
import logging
import httpx

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP


# ==========================================
# 1. LOAD ENVIRONMENT VARIABLES
# ==========================================

load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
GITHUB_API = "https://api.github.com"


# ==========================================
# 2. CONFIGURE LOGGING
# ==========================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


# ==========================================
# 3. INITIALIZE MCP SERVER
# ==========================================

mcp = FastMCP("github-mcp-server")


# ==========================================
# 4. GITHUB API REQUEST HELPER
# ==========================================

def github_request(endpoint, params=None):
    """Send an authenticated request to GitHub API."""

    if not GITHUB_TOKEN:
        raise ValueError("GitHub token is missing!")

    headers = {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28"
    }

    try:
        logger.info("Sending GitHub API request: %s", endpoint)

        with httpx.Client(timeout=20) as client:

            response = client.get(
                f"{GITHUB_API}{endpoint}",
                headers=headers,
                params=params
            )

            response.raise_for_status()

            logger.info(
                "GitHub API request successful. Status: %s",
                response.status_code
            )

            return response.json()

    except httpx.TimeoutException:
        logger.error("GitHub API request timed out: %s", endpoint)

        raise TimeoutError(
            "GitHub API request timed out. Please try again."
        )

    except httpx.HTTPStatusError as e:
        logger.error(
            "GitHub API returned HTTP %s for %s",
            e.response.status_code,
            endpoint
        )

        raise Exception(
            f"GitHub API error: HTTP {e.response.status_code}"
        )

    except httpx.RequestError:
        logger.exception(
            "Network error while accessing GitHub: %s",
            endpoint
        )

        raise ConnectionError(
            "Unable to connect to GitHub. Check your internet connection."
        )


# ==========================================
# 5. TOOL: LIST MY REPOSITORIES
# ==========================================

@mcp.tool()
def list_my_repositories(limit: int = 10) -> list:
    """List up to the requested number of accessible repositories."""

    logger.info("Fetching repositories. Maximum requested: %s", limit)

    # Input validation

    if not isinstance(limit, int) or isinstance(limit, bool):
        raise ValueError("Limit must be an integer.")

    if not 1 <= limit <= 500:
        raise ValueError("Limit must be between 1 and 500.")

    # Pagination

    page = 1
    all_repositories = []

    while True:

        # Calculate how many repositories are still required

        remaining = limit - len(all_repositories)

        # GitHub allows a maximum of 100 per request

        per_page = min(100, remaining)

        logger.info("Fetching repository page: %s", page)

        repositories = github_request(
            "/user/repos",
            {
                "sort": "updated",
                "per_page": per_page,
                "page": page
            }
        )

        # Stop if GitHub has no more repositories

        if not repositories:
            logger.info("No more repositories available.")
            break

        # Add current page repositories

        all_repositories.extend(repositories)

        logger.info(
            "Total repositories collected: %s",
            len(all_repositories)
        )

        # Stop once requested limit is reached

        if len(all_repositories) >= limit:
            break

        page += 1

    logger.info(
        "Total repositories returned: %s",
        len(all_repositories)
    )

    # Return required repository details

    return [
        {
            "name": repo["name"],
            "full_name": repo["full_name"],
            "description": repo["description"],
            "url": repo["html_url"],
            "private": repo["private"]
        }
        for repo in all_repositories
    ]


# ==========================================
# 6. TOOL: GET REPOSITORY DETAILS
# ==========================================

@mcp.tool()
def get_repository(owner: str, repo: str) -> dict:
    """Get details about a specific GitHub repository."""

    # Input validation

    if not owner.strip() or not repo.strip():
        raise ValueError(
            "Owner and repository name cannot be empty."
        )

    logger.info("Fetching repository: %s/%s", owner, repo)

    data = github_request(f"/repos/{owner}/{repo}")

    logger.info(
        "Repository fetched successfully: %s/%s",
        owner,
        repo
    )

    return {
        "name": data["name"],
        "full_name": data["full_name"],
        "description": data["description"],
        "stars": data["stargazers_count"],
        "forks": data["forks_count"],
        "language": data["language"],
        "url": data["html_url"]
    }


# ==========================================
# 7. RUN MCP SERVER
# ==========================================

if __name__ == "__main__":
    logger.info("Starting GitHub MCP Server...")
    mcp.run()

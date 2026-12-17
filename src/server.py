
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

    while len(all_repositories) < limit:

        remaining = limit - len(all_repositories)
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

        if not repositories:
            logger.info("No more repositories available.")
            break

        all_repositories.extend(repositories)

        logger.info(
            "Total repositories collected: %s",
            len(all_repositories)
        )

        page += 1

    all_repositories = all_repositories[:limit]

    logger.info(
        "Total repositories returned: %s",
        len(all_repositories)
    )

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

    if (
        not isinstance(owner, str)
        or not isinstance(repo, str)
        or not owner.strip()
        or not repo.strip()
    ):
        raise ValueError(
            "Owner and repository name must be non-empty strings."
        )

    owner = owner.strip()
    repo = repo.strip()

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
# 7. TOOL: LIST REPOSITORY ISSUES
# ==========================================

@mcp.tool()
def list_repository_issues(
    owner: str,
    repo: str,
    state: str = "open",
    limit: int = 10
) -> list:
    """List issues in a GitHub repository."""

    # Input validation

    if (
        not isinstance(owner, str)
        or not isinstance(repo, str)
        or not owner.strip()
        or not repo.strip()
    ):
        raise ValueError(
            "Owner and repository name must be non-empty strings."
        )

    owner = owner.strip()
    repo = repo.strip()

    if not isinstance(state, str) or state not in ["open", "closed", "all"]:
        raise ValueError(
            "State must be open, closed, or all."
        )

    if not isinstance(limit, int) or isinstance(limit, bool):
        raise ValueError("Limit must be an integer.")

    if not 1 <= limit <= 500:
        raise ValueError("Limit must be between 1 and 500.")

    logger.info(
        "Fetching %s issues from %s/%s",
        state,
        owner,
        repo
    )

    # Pagination

    page = 1
    all_issues = []

    while len(all_issues) < limit:

        remaining = limit - len(all_issues)
        per_page = min(100, remaining)

        issues = github_request(
            f"/repos/{owner}/{repo}/issues",
            {
                "state": state,
                "per_page": per_page,
                "page": page
            }
        )

        if not issues:
            logger.info("No more issues available.")
            break

        # GitHub's issues endpoint also returns pull requests.
        # Exclude pull requests from the results.

        actual_issues = [
            issue for issue in issues
            if "pull_request" not in issue
        ]

        all_issues.extend(actual_issues)

        logger.info(
            "Total actual issues collected: %s",
            len(all_issues)
        )

        page += 1

    all_issues = all_issues[:limit]

    logger.info(
        "Returning %s issues from %s/%s",
        len(all_issues),
        owner,
        repo
    )

    return [
        {
            "number": issue["number"],
            "title": issue["title"],
            "state": issue["state"],
            "author": issue["user"]["login"],
            "labels": [
                label["name"] for label in issue["labels"]
            ],
            "url": issue["html_url"],
            "created_at": issue["created_at"],
            "comments": issue["comments"]
        }
        for issue in all_issues
    ]


# ==========================================
# 8. RUN MCP SERVER
# ==========================================

if __name__ == "__main__":
    logger.info("Starting GitHub MCP Server...")
    mcp.run()

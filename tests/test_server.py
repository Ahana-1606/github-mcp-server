
import sys
from pathlib import Path

import pytest

# ==========================================
# 1. IMPORT SERVER MODULE
# ==========================================

# Add the src folder to Python's module search path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_PATH = PROJECT_ROOT / "src"

sys.path.insert(0, str(SRC_PATH))

import server


# ==========================================
# 2. SAMPLE REPOSITORY DATA
# ==========================================

def sample_repo(number=1):
    return {
        "name": f"repo-{number}",
        "full_name": f"testuser/repo-{number}",
        "description": "Test repository",
        "html_url": f"https://github.com/testuser/repo-{number}",
        "private": False
    }


# ==========================================
# 3. TEST LIST REPOSITORIES
# ==========================================

def test_list_repositories_success(monkeypatch):

    def mock_github_request(endpoint, params=None):
        return [
            sample_repo(1),
            sample_repo(2)
        ]

    monkeypatch.setattr(
        server,
        "github_request",
        mock_github_request
    )

    result = server.list_my_repositories(limit=2)

    assert len(result) == 2
    assert result[0]["name"] == "repo-1"
    assert result[1]["full_name"] == "testuser/repo-2"


# ==========================================
# 4. TEST INVALID LIMIT VALUES
# ==========================================

@pytest.mark.parametrize("limit", [0, 501, -1])
def test_list_repositories_invalid_limit(limit):

    with pytest.raises(
        ValueError,
        match="between 1 and 500"
    ):
        server.list_my_repositories(limit=limit)


# ==========================================
# 5. TEST INVALID LIMIT TYPES
# ==========================================

@pytest.mark.parametrize("limit", ["hello", 2.5, True])
def test_list_repositories_invalid_type(limit):

    with pytest.raises(
        ValueError,
        match="must be an integer"
    ):
        server.list_my_repositories(limit=limit)


# ==========================================
# 6. TEST PAGINATION
# ==========================================

def test_list_repositories_pagination(monkeypatch):

    calls = []

    def mock_github_request(endpoint, params=None):

        calls.append(params)

        if params["page"] == 1:
            return [
                sample_repo(i)
                for i in range(1, 101)
            ]

        if params["page"] == 2:
            return [
                sample_repo(i)
                for i in range(101, 121)
            ]

        return []

    monkeypatch.setattr(
        server,
        "github_request",
        mock_github_request
    )

    result = server.list_my_repositories(limit=120)

    assert len(result) == 120
    assert len(calls) == 2

    assert calls[0]["per_page"] == 100
    assert calls[0]["page"] == 1

    assert calls[1]["per_page"] == 20
    assert calls[1]["page"] == 2


# ==========================================
# 7. TEST GET REPOSITORY DETAILS
# ==========================================

def test_get_repository_success(monkeypatch):

    def mock_github_request(endpoint, params=None):

        return {
            "name": "test-repo",
            "full_name": "testuser/test-repo",
            "description": "A test project",
            "stargazers_count": 10,
            "forks_count": 3,
            "language": "Python",
            "html_url": "https://github.com/testuser/test-repo"
        }

    monkeypatch.setattr(
        server,
        "github_request",
        mock_github_request
    )

    result = server.get_repository(
        "testuser",
        "test-repo"
    )

    assert result["name"] == "test-repo"
    assert result["full_name"] == "testuser/test-repo"
    assert result["stars"] == 10
    assert result["forks"] == 3
    assert result["language"] == "Python"


# ==========================================
# 8. TEST INVALID REPOSITORY INPUT
# ==========================================

@pytest.mark.parametrize(
    "owner, repo",
    [
        ("", "test-repo"),
        ("testuser", ""),
        (" ", "test-repo"),
        ("testuser", " ")
    ]
)
def test_get_repository_invalid_input(owner, repo):

    with pytest.raises(
        ValueError,
        match="cannot be empty"
    ):
        server.get_repository(owner, repo)

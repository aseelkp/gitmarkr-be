from ast import Dict
import httpx
from fastapi import HTTPException


class GithubService:
    def __init__(self) -> None:

        self.BASE_URL = "https://api.github.com"

    async def search_users(
        self, query: str, page: int = 1, per_page: int = 30
    ) -> list[dict]:

        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{self.BASE_URL}/search/users",
                    params={"q": query, "page": page, "per_page": per_page},
                    headers={"Accept": "application/vnd.github.v3+json"},
                    timeout=30.0,
                )

                response.raise_for_status()
                return response.json()
            except httpx.HTTPStatusError as e:
                raise HTTPException(status_code=500, detail=f"GitHub API error: {e}")
            except httpx.RequestError as e:
                raise HTTPException(
                    status_code=500, detail=f"Request to GitHub API failed: {e}"
                )
            except Exception as e:
                raise HTTPException(
                    status_code=500, detail=f"An unexpected error occurred: {e}"
                )

    async def search_repositories(
        self, query: str, page: int = 1, per_page: int = 30
    ) -> list[dict]:
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{self.BASE_URL}/search/repositories",
                    params={"q": query, "page": page, "per_page": per_page},
                    headers={"Accept": "application/vnd.github.v3+json"},
                    timeout=30.0,
                )
                response.raise_for_status()
                return response.json()
            except httpx.HTTPStatusError as e:
                raise HTTPException(status_code=500, detail=f"GitHub API error: {e}")
            except httpx.RequestError as e:
                raise HTTPException(
                    status_code=500, detail=f"Request to GitHub API failed: {e}"
                )
            except Exception as e:
                raise HTTPException(
                    status_code=500, detail=f"An unexpected error occurred: {e}"
                )

    async def get_user_repositories(
        self, username: str, page: int = 1, per_page: int = 30
    ) -> list[dict]:
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{self.BASE_URL}/users/{username}/repos",
                    params={"page": page, "per_page": per_page},
                    headers={"Accept": "application/vnd.github.v3+json"},
                    timeout=30.0,
                )
                response.raise_for_status()
                return response.json()
            except httpx.HTTPStatusError as e:
                raise HTTPException(status_code=500, detail=f"GitHub API error: {e}")
            except httpx.RequestError as e:
                raise HTTPException(
                    status_code=500, detail=f"Request to GitHub API failed: {e}"
                )
            except Exception as e:
                raise HTTPException(
                    status_code=500, detail=f"An unexpected error occurred: {e}"
                )

    async def get_repository_details(self, owner: str, repo: str) -> Dict:
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{self.BASE_URL}/repos/{owner}/{repo}",
                    headers={"Accept": "application/vnd.github.v3+json"},
                    timeout=30.0,
                )
            except httpx.HTTPStatusError as e:
                raise HTTPException(status_code=500, detail=f"GitHub API error: {e}")
            except httpx.RequestError as e:
                raise HTTPException(
                    status_code=500, detail=f"Request to GitHub API failed: {e}"
                )
            except Exception as e:
                raise HTTPException(
                    status_code=500, detail=f"An unexpected error occurred: {e}"
                )

    async def validate_repository_exists(self, repo_url: str) -> Dict:

        try:
            if not repo_url.startswith("https://github.com/"):
                raise HTTPException(status_code=400, detail="Invalid repository URL")

            parts = repo_url.replace("https://github.com/", "").split("/")
            if len(parts) < 2:
                raise HTTPException(status_code=400, detail="Invalid repository URL")

            owner = parts[0]
            repo = parts[1]

            return await self.get_repository_details(owner, repo)
        except HTTPException as e:
            raise e
        except Exception as e:
            raise HTTPException(
                status_code=500, detail=f"An unexpected error occurred: {e}"
            )

    def formate_repository_details(self, repository_details: Dict) -> Dict:
        return {
            "name": repository_details.get("name"),
            "url": repository_details.get("html_url"),
            "description": repository_details.get("description"),
            "stars": repository_details.get("stargazers_count"),
            "forks": repository_details.get("forks_count"),
            "language": repository_details.get("language"),
            "owner": repository_details.get("owner").get("login"),
        }


github_service = GithubService()

import requests
from langchain_core.documents import Document
from config import GITLAB_URL, GITLAB_TOKEN, GITLAB_GROUP_ID


class GitLabLoader:
    """Loads README files and wikis from GitLab group repositories."""

    def __init__(self):
        self.base_url = GITLAB_URL.rstrip("/")
        self.headers = {"PRIVATE-TOKEN": GITLAB_TOKEN}
        self.group_id = GITLAB_GROUP_ID

    def _get_projects(self) -> list[dict]:
        url = f"{self.base_url}/api/v4/groups/{self.group_id}/projects"
        params = {"per_page": 100, "include_subgroups": True}
        resp = requests.get(url, headers=self.headers, params=params, timeout=30)
        resp.raise_for_status()
        return resp.json()

    def _get_readme(self, project_id: int, project_name: str):
        for filename in ["README.md", "readme.md", "README.rst"]:
            url = f"{self.base_url}/api/v4/projects/{project_id}/repository/files/{filename}/raw"
            params = {"ref": "main"}
            resp = requests.get(url, headers=self.headers, params=params, timeout=15)
            if resp.status_code == 200:
                return Document(
                    page_content=f"# {project_name}\n\n{resp.text}",
                    metadata={
                        "source": "gitlab",
                        "title": f"{project_name} README",
                        "project_id": project_id,
                        "filename": filename,
                    },
                )
            params["ref"] = "master"
            resp = requests.get(url, headers=self.headers, params=params, timeout=15)
            if resp.status_code == 200:
                return Document(
                    page_content=f"# {project_name}\n\n{resp.text}",
                    metadata={
                        "source": "gitlab",
                        "title": f"{project_name} README",
                        "project_id": project_id,
                        "filename": filename,
                    },
                )
        return None

    def load(self) -> list[Document]:
        documents = []
        try:
            projects = self._get_projects()
        except Exception:
            return documents

        for project in projects:
            pid = project.get("id")
            name = project.get("name", "")
            doc = self._get_readme(pid, name)
            if doc:
                documents.append(doc)
        return documents

import requests
from langchain_core.documents import Document
from config import JIRA_URL, JIRA_USERNAME, JIRA_API_TOKEN, JIRA_PROJECT_KEY


class JiraLoader:
    """Loads issues from a Jira project via REST API."""

    def __init__(self):
        self.base_url = JIRA_URL.rstrip("/")
        self.auth = (JIRA_USERNAME, JIRA_API_TOKEN)
        self.project_key = JIRA_PROJECT_KEY

    def _search_issues(self, start: int = 0, max_results: int = 50) -> list[dict]:
        url = f"{self.base_url}/rest/api/3/search"
        payload = {
            "jql": f"project = {self.project_key} ORDER BY created DESC",
            "startAt": start,
            "maxResults": max_results,
            "fields": ["summary", "description", "issuetype", "status", "assignee", "labels"],
        }
        resp = requests.post(url, json=payload, auth=self.auth, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        return data.get("issues", []), data.get("total", 0)

    def load(self) -> list[Document]:
        documents = []
        start = 0
        while True:
            issues, total = self._search_issues(start=start)
            if not issues:
                break
            for issue in issues:
                key = issue.get("key", "")
                fields = issue.get("fields", {})
                summary = fields.get("summary", "")
                desc_raw = fields.get("description") or {}
                description = self._extract_description(desc_raw)
                issue_type = fields.get("issuetype", {}).get("name", "")
                status = fields.get("status", {}).get("name", "")
                labels = ", ".join(fields.get("labels", []))
                content = f"[{issue_type}] {key}: {summary}\nStatus: {status}\nLabels: {labels}\n\n{description}"
                doc = Document(
                    page_content=content,
                    metadata={
                        "source": "jira",
                        "title": f"{key}: {summary}",
                        "issue_key": key,
                        "url": f"{self.base_url}/browse/{key}",
                    },
                )
                documents.append(doc)
            start += len(issues)
            if start >= total:
                break
        return documents

    def _extract_description(self, desc) -> str:
        if isinstance(desc, str):
            return desc
        if isinstance(desc, dict):
            texts = []
            for block in desc.get("content", []):
                for inline in block.get("content", []):
                    if inline.get("type") == "text":
                        texts.append(inline.get("text", ""))
            return " ".join(texts)
        return ""

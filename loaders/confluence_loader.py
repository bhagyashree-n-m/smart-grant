import requests
from langchain_core.documents import Document
from config import CONFLUENCE_URL, CONFLUENCE_USERNAME, CONFLUENCE_API_TOKEN, CONFLUENCE_SPACE_KEY


class ConfluenceLoader:
    """Loads pages from a Confluence space via REST API."""

    def __init__(self):
        self.base_url = CONFLUENCE_URL.rstrip("/")
        self.auth = (CONFLUENCE_USERNAME, CONFLUENCE_API_TOKEN)
        self.space_key = CONFLUENCE_SPACE_KEY

    def _get_pages(self, start: int = 0, limit: int = 50) -> list[dict]:
        url = f"{self.base_url}/rest/api/content"
        params = {
            "spaceKey": self.space_key,
            "expand": "body.storage,metadata.labels",
            "start": start,
            "limit": limit,
        }
        resp = requests.get(url, params=params, auth=self.auth, timeout=30)
        resp.raise_for_status()
        return resp.json().get("results", [])

    def load(self) -> list[Document]:
        documents = []
        start = 0
        while True:
            pages = self._get_pages(start=start)
            if not pages:
                break
            for page in pages:
                title = page.get("title", "")
                body = page.get("body", {}).get("storage", {}).get("value", "")
                import re
                clean_body = re.sub(r"<[^>]+>", " ", body)
                clean_body = re.sub(r"\s+", " ", clean_body).strip()
                page_url = f"{self.base_url}/wiki/spaces/{self.space_key}/pages/{page.get('id', '')}"
                doc = Document(
                    page_content=f"{title}\n\n{clean_body}",
                    metadata={
                        "source": "confluence",
                        "title": title,
                        "page_id": page.get("id", ""),
                        "url": page_url,
                    },
                )
                documents.append(doc)
            start += len(pages)
        return documents

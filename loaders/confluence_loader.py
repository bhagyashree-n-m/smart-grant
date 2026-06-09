import re
import requests
from langchain_core.documents import Document
from config import (
    CONFLUENCE_URL,
    CONFLUENCE_USERNAME,
    CONFLUENCE_API_TOKEN,
    CONFLUENCE_SPACE_KEY,
    CONFLUENCE_PAGE_ID,
)


class ConfluenceLoader:
    """Loads pages from a Confluence space via REST API."""

    def __init__(self):
        self.base_url = CONFLUENCE_URL.rstrip("/")
        self.auth = (CONFLUENCE_USERNAME, CONFLUENCE_API_TOKEN)
        self.space_key = CONFLUENCE_SPACE_KEY
        self.page_id = CONFLUENCE_PAGE_ID

    def _page_to_document(self, page: dict) -> Document:
        title = page.get("title", "")
        body = page.get("body", {}).get("storage", {}).get("value", "")
        clean_body = re.sub(r"<[^>]+>", " ", body)
        clean_body = re.sub(r"\s+", " ", clean_body).strip()
        page_id = page.get("id", "")
        page_url = f"{self.base_url}/wiki/spaces/{self.space_key}/pages/{page_id}"
        return Document(
            page_content=f"{title}\n\n{clean_body}",
            metadata={
                "source": "confluence",
                "title": title,
                "page_id": page_id,
                "url": page_url,
            },
        )

    def _get_page_by_id(self, page_id: str) -> dict:
        """Fetch a single page by its ID."""
        url = f"{self.base_url}/wiki/rest/api/content/{page_id}"
        params = {"expand": "body.storage,metadata.labels"}
        resp = requests.get(url, params=params, auth=self.auth, timeout=30)
        resp.raise_for_status()
        return resp.json()

    def _get_children(self, page_id: str, start: int = 0, limit: int = 50) -> list[dict]:
        """Fetch child pages of a given page ID."""
        url = f"{self.base_url}/wiki/rest/api/content/{page_id}/child/page"
        params = {
            "expand": "body.storage,metadata.labels",
            "start": start,
            "limit": limit,
        }
        resp = requests.get(url, params=params, auth=self.auth, timeout=30)
        resp.raise_for_status()
        return resp.json().get("results", [])

    def _get_pages(self, start: int = 0, limit: int = 50) -> list[dict]:
        """Fetch all pages in the configured space."""
        url = f"{self.base_url}/wiki/rest/api/content"  # Fixed: added /wiki prefix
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

        if self.page_id:
            # Load the specific target page
            root_page = self._get_page_by_id(self.page_id)
            documents.append(self._page_to_document(root_page))

            # Load all child pages of the target page
            start = 0
            while True:
                children = self._get_children(self.page_id, start=start)
                if not children:
                    break
                for child in children:
                    documents.append(self._page_to_document(child))
                start += len(children)
        else:
            # Fallback: load all pages in the space
            start = 0
            while True:
                pages = self._get_pages(start=start)
                if not pages:
                    break
                for page in pages:
                    documents.append(self._page_to_document(page))
                start += len(pages)

        return documents

import chromadb
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from config import CHROMA_PERSIST_DIR, CHROMA_COLLECTION_NAME


class VectorStoreManager:
    def __init__(self, embeddings: HuggingFaceEmbeddings):
        self.embeddings = embeddings
        self.client = chromadb.PersistentClient(path=CHROMA_PERSIST_DIR)
        self.store = Chroma(
            client=self.client,
            collection_name=CHROMA_COLLECTION_NAME,
            embedding_function=self.embeddings,
        )

    def add_documents(self, documents: list[Document]):
        if documents:
            self.store.add_documents(documents)

    def get_retriever(self, k: int = 5):
        return self.store.as_retriever(search_kwargs={"k": k})

    def stats(self) -> dict:
        collection = self.client.get_or_create_collection(CHROMA_COLLECTION_NAME)
        return {
            "collection": CHROMA_COLLECTION_NAME,
            "document_count": collection.count(),
            "persist_dir": CHROMA_PERSIST_DIR,
        }

    def reset(self):
        self.client.delete_collection(CHROMA_COLLECTION_NAME)
        self.store = Chroma(
            client=self.client,
            collection_name=CHROMA_COLLECTION_NAME,
            embedding_function=self.embeddings,
        )

from typing import Optional


from langchain_huggingface import HuggingFaceEmbeddings
from langchain_ollama import ChatOllama
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from vector_store import VectorStoreManager
from loaders.confluence_loader import ConfluenceLoader
from loaders.jira_loader import JiraLoader
from loaders.gitlab_loader import GitLabLoader
from config import (
    EMBEDDING_MODEL,
    OLLAMA_MODEL,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    TOP_K_RESULTS,
)

# ONBOARDING_PROMPT = PromptTemplate(
#     input_variables=["context", "question"],
#     template="""You are a helpful onboarding assistant. Use the following context from internal
# documentation (Confluence, Jira, GitLab) to answer the question clearly and concisely.
# If you don't know the answer based on the provided context, say so honestly.

# Context:
# {context}

# Question: {question}

# Answer:""",
# )


class RAGService:
    def __init__(self):
        from config import (
            EMBEDDING_MODEL,
            OLLAMA_MODEL,
        )

        self.embeddings = HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL
        )

        self.llm = ChatOllama(
            model=OLLAMA_MODEL,
            temperature=0.2
        )
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP,
        )
        self.vector_store_manager = VectorStoreManager(self.embeddings)
        self._qa_chain = None

    # def _build_qa_chain(self):
    #     retriever = self.vector_store_manager.get_retriever(k=TOP_K_RESULTS)
    #     self._qa_chain = RetrievalQA.from_chain_type(
    #         llm=self.llm,
    #         chain_type="stuff",
    #         retriever=retriever,
    #         return_source_documents=True,
    #         chain_type_kwargs={"prompt": ONBOARDING_PROMPT},
    #     )
    def _build_qa_chain(self):
        self.retriever = self.vector_store_manager.get_retriever(
        k=TOP_K_RESULTS
    )

    def ingest(self, sources: list[str]) -> dict:
        docs: list[Document] = []
        results = {}

        if "confluence" in sources:
            loader = ConfluenceLoader()
            confluence_docs = loader.load()
            docs.extend(confluence_docs)
            results["confluence"] = len(confluence_docs)

        if "jira" in sources:
            loader = JiraLoader()
            jira_docs = loader.load()
            docs.extend(jira_docs)
            results["jira"] = len(jira_docs)

        if "gitlab" in sources:
            loader = GitLabLoader()
            gitlab_docs = loader.load()
            docs.extend(gitlab_docs)
            results["gitlab"] = len(gitlab_docs)

        if "local" in sources:
            from langchain_community.document_loaders import (
                DirectoryLoader,
                TextLoader,
            )
            import os

            knowledge_dir = "./knowledge"

            if os.path.exists(knowledge_dir):

                md_loader = DirectoryLoader(
                    knowledge_dir,
                    glob="**/*.md",
                    loader_cls=TextLoader,
                    loader_kwargs={"encoding": "utf-8"},
                )

                txt_loader = DirectoryLoader(
                    knowledge_dir,
                    glob="**/*.txt",
                    loader_cls=TextLoader,
                    loader_kwargs={"encoding": "utf-8"},
                )

                local_docs = md_loader.load()

                try:
                    local_docs.extend(txt_loader.load())
                except:
                    pass

                docs.extend(local_docs)
                results["local"] = len(local_docs)

        # Always chunk and store — regardless of which sources were requested
        if docs:
            chunks = self.splitter.split_documents(docs)
            self.vector_store_manager.add_documents(chunks)
            results["total_chunks"] = len(chunks)
        
        self._build_qa_chain()
        return results

    # def query(self, question: str, role: Optional[str] = None, team: Optional[str] = None):
    #     if self._qa_chain is None:
    #         self._build_qa_chain()

    #     enriched = question
    #     if role:
    #         enriched = f"[Role: {role}] {enriched}"
    #     if team:
    #         enriched = f"[Team: {team}] {enriched}"

    #     result = self._qa_chain.invoke({"query": enriched})
    #     answer = result["result"]
    #     sources = [
    #         {
    #             "source": doc.metadata.get("source", "unknown"),
    #             "title": doc.metadata.get("title", ""),
    #             "page": doc.metadata.get("page", ""),
    #         }
    #         for doc in result.get("source_documents", [])
    #     ]
    #     return answer, sources
    
    def query(
        self,
        question: str,
        role: Optional[str] = None,
        team: Optional[str] = None,
    ):
        if not hasattr(self, "retriever"):
            self._build_qa_chain()

        enriched = question

        if role:
            enriched = f"[Role: {role}] {enriched}"

        if team:
            enriched = f"[Team: {team}] {enriched}"

        docs = self.retriever.invoke(enriched)

        context = "\n\n".join(
            [doc.page_content for doc in docs]
        )

        prompt = f"""
    You are a helpful onboarding assistant.

    Use ONLY the context below to answer.

    Context:
    {context}

    Question:
    {enriched}

    Answer:
    """

        response = self.llm.invoke(prompt)

        answer = response.content

        sources = [
            {
                "source": doc.metadata.get("source", "unknown"),
                "title": doc.metadata.get("title", ""),
            }
            for doc in docs
        ]

        return answer, sources

    def get_stats(self) -> dict:
        return self.vector_store_manager.stats()

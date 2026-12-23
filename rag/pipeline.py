from pathlib import Path
from rag.query_logger import log_query
from langchain_community.vectorstores import FAISS
from langchain_community.vectorstores.utils import DistanceStrategy

from rag.security import filter_documents
from rag.embeddings import YandexEmbeddings
from rag.llm import YandexLLM
from rag.prompts import SYSTEM_PROMPT, build_prompt


BASE_DIR = Path(__file__).resolve().parent
INDEX_DIR = BASE_DIR / "faiss_index"
MANIFEST_PATH = BASE_DIR / "index_manifest.json"

TOP_K = 3


class RAGPipeline:
    def __init__(self):
        self.embeddings = YandexEmbeddings()
        self.llm = YandexLLM()

        self.vector_store = None
        self.index_version = None

        self.reload_index()

    def reload_index(self):
        version = MANIFEST_PATH.stat().st_mtime_ns

        if version != self.index_version:
            self.vector_store = FAISS.load_local(
                str(INDEX_DIR),
                self.embeddings,
                allow_dangerous_deserialization=True,
                normalize_L2=True,
                distance_strategy=DistanceStrategy.EUCLIDEAN_DISTANCE
            )

            self.index_version = version

    def ask(self, question: str) -> str:
        documents = []

        try:
            self.reload_index()

            documents = self.vector_store.similarity_search(
                question,
                k=TOP_K
            )

            documents = filter_documents(documents)

            if not documents:
                answer = "Я не знаю"
            else:
                context = "\n\n".join(
                    f"Источник: {doc.metadata['source']}\n"
                    f"Текст: {doc.page_content}"
                    for doc in documents
                )

                user_prompt = build_prompt(question, context)

                answer = self.llm.generate(
                    SYSTEM_PROMPT,
                    user_prompt
                )

            log_query(question, answer, documents)

            return answer

        except Exception as error:
            log_query(question, "", documents, str(error))
            raise
            self.reload_index()

            documents = self.vector_store.similarity_search(
                question,
                k=TOP_K
            )

            documents = filter_documents(documents)

            if not documents:
                return "Я не знаю"

            context = "\n\n".join(
                f"Источник: {doc.metadata['source']}\n"
                f"Текст: {doc.page_content}"
                for doc in documents
            )

            user_prompt = build_prompt(question, context)

            return self.llm.generate(SYSTEM_PROMPT, user_prompt)
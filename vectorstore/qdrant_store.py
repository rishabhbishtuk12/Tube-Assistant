from langchain_qdrant import QdrantVectorStore
from openai import OpenAI
from langchain_google_genai import GoogleGenerativeAIEmbeddings
import os
from dotenv import load_dotenv

class VectorStore:

    def __init__(self):
        load_dotenv()
        self.embedding_api = os.getenv('GOOGLE_API')
        self.embeddings = GoogleGenerativeAIEmbeddings( model="models/gemini-embedding-001", api_key = self.embedding_api)
        # vector_docs = embeddings.embed_documents(docs)
        self.qdrant = QdrantVectorStore.from_existing_collection(
            # documents=[],
            url="http://localhost:6333",
            collection_name="youtube_docs",
            embedding= self.embeddings,
           
        )

    def add_documents(self, docs):
        self.qdrant.add_documents(documents=docs)
        print("doc added")

    def search(self, query, video_id, k):
        all_results = []
        for queries in query:
            search_result = self.qdrant.similarity_search(queries , k, filter={"video_id": video_id})
            all_results.extend(search_result)

        unique_docs = []
        seen = set()

        for doc in all_results:
            if doc.page_content not in seen:
                unique_docs.append(doc)
                seen.add(doc.page_content)
        
        return unique_docs

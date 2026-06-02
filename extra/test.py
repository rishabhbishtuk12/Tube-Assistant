# create_collection.py

from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance


def create_collection():
    client = QdrantClient(url="http://localhost:6333")

    collection_name = "youtube_docs"

    # check if already exists
    if client.collection_exists(collection_name):
        print("Collection already exists ✅")
        return

    # create collection
    client.create_collection(
        collection_name=collection_name,
        vectors_config=VectorParams(
            size=3072,          # 🔥 IMPORTANT (depends on embedding model)
            distance=Distance.COSINE
        )
    )

    print("Collection created successfully 🚀")


if __name__ == "__main__":
    create_collection()
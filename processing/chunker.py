from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

class Chunk:
    def chunking(self, text):
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=200, 
            chunk_overlap=50
        )
        texts = text_splitter.split_text(text)

        #chunk to doc 
        docs = [Document(page_content=text) for text in texts]
        return docs
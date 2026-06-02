from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.proxies import GenericProxyConfig
import json
import os
from dotenv import load_dotenv
from urllib.parse import urlparse, parse_qs
from langchain_text_splitters import CharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from langchain_core.documents import Document

load_dotenv()

embedding_api = os.getenv('GOOGLE_API')



trans = """

Artificial Intelligence is transforming the way we interact with technology. 
Machine learning allows systems to learn from data and improve over time without being explicitly programmed.

In recent years, large language models have become very popular. These models can generate human-like text, answer questions, and assist with coding tasks.

Retrieval Augmented Generation, often called RAG, combines information retrieval with language models. Instead of relying only on what the model was trained on, RAG retrieves relevant documents and provides them as context to the model.

This approach improves accuracy and reduces hallucinations. Many modern AI assistants and search engines use RAG to provide more reliable answers.

Understanding how chunking, embeddings, and vector databases work together is essential when building a RAG pipeline.
"""


# Chunking
def Chunking : 
text_splitter = CharacterTextSplitter.from_tiktoken_encoder(
    encoding_name="cl100k_base", 
    chunk_size=50, chunk_overlap=20
)
texts = text_splitter.split_text(trans)

#chunk to doc 
docs = [Document(page_content=text) for text in texts]


# Embeddings
embeddings = GoogleGenerativeAIEmbeddings(
model="models/gemini-embedding-001", api_key =embedding_api)
# vector = embeddings.embed_query(texts)
# print(vector)

#vector DB

qdrant = QdrantVectorStore.from_documents(
    documents=[],
    url="http://localhost:6333",
    # prefer_grpc=True,
    collection_name="my_documents",
    embedding=embeddings 
)
qdrant.add_documents(documents=docs)


search_result = qdrant.similarity_search(
    query = "What is AI"
)
print(search_result)


context_prompt = """
You are a helpful and expert Ai Assistant at making different queries from a single query. 
Your work is to divide the User Query into 3 different queries.


Rules:
1. Query context should be the same; it should not be changed.
2. All the generated queries should be related to the user query.
3. Create only 3 different queries

Output JSON Format:
    {{
    "step": "generate_question",
    "content": "string",
    }}




Example 1:
User query : What is Machine Learning?

Output:
1.  What is a machine ?
2. What is Learning ?
3. What is Machine Learning?

Example 2: 
User query : make question from this video

Output :
1. What is the main topic explained in this video? 
2. Important question in this video 
3. What important points or concepts are discussed in the video?
4. What questions can be created from the content of this video?

Example 3:
User Query: Give me summery of this youtube video 

Output:
1. What topics are discussed in this YouTube video?
2. What information does this YouTube video provide?
3. What is the overall explanation given in this YouTube video?

Example 4:
User Query: Make 20 Question 

Output:
1. What are the Question covered in the given content
2. Create 20 questions for better understanding of the topic
3. Create 20 Important questions





""" 







# print(vector)





def get_video_id(url):
    if "youtu.be" in url:
        return url.split("/")[-1].split("?")[0]
    elif "youtube.com" in url:
        return parse_qs(urlparse(url).query)["v"][0]


def transcript_Of_Video(video_id):

    try:
        # Retrieve the transcript
        ytt_api = YouTubeTranscriptApi()
        transcript_list = ytt_api.list(video_id)
        language_code = []

        # all requests done by ytt_api will now be proxied using the defined proxy URLs
        ytt_api.fetch(video_id)


        for lang in transcript_list:
            language_code.append(lang.language_code)
        transcript = transcript_list.find_transcript(language_code).fetch()
        # print(transcript)
        for snippet in transcript:
            yt_subtitle = yt_subtitle + snippet.text 
           


        # print(transcript.to_raw_data())
        return transcript

    except Exception as e:
        return f"An error occurred: {e}"




url = "https://youtu.be/NHk7scrb_9I?si=TEAvddNcAqRtWlx5"
video_id = get_video_id(url)
trans = transcript_Of_Video(video_id)
print(trans)

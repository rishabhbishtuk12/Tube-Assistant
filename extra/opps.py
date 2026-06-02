

import json
import os
from dotenv import load_dotenv
from urllib.parse import urlparse, parse_qs

from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from langchain_core.documents import Document
from openai import OpenAI


class TranscriptLoader:

    def __init__(self):
        self.cache = {}

    def load(self, video_id):
        if video_id in self.cache :
            # Retrieve the transcript if present in the cache
            return self.cache [video_id]

        else: 
            try:
                # Retrieve the transcript
                ytt_api = YouTubeTranscriptApi()
                transcript_list = ytt_api.list(video_id)
                language_code = [lang.language_code for lang in transcript_list]

                # all requests done by ytt_api will now be proxied using the defined proxy URLs
          
                transcript = transcript_list.find_transcript(language_code).fetch()
                # print(transcript)

                yt_subtitle = ""
                for snippet in transcript:
                    yt_subtitle = yt_subtitle + snippet.text + " "
                # print(transcript.to_raw_data())
                self.cache[video_id] = yt_subtitle
                return yt_subtitle

            except Exception as e:
                return f"An error occurred: {e}"


class Chunk:
    def chunking(self, text):
        text_splitter =  RecursiveCharacterTextSplitter(
            chunk_size=200, 
            chunk_overlap=50
        )
        texts = text_splitter.split_text(text)

        #chunk to doc 
        docs = [Document(page_content=text) for text in texts]
        return docs
    
class VectorStore:

    def __init__(self):
        load_dotenv()
        self.embedding_api = os.getenv('GOOGLE_API')
        self.embeddings = GoogleGenerativeAIEmbeddings( model="models/gemini-embedding-001", api_key = self.embedding_api)
        # vector_docs = embeddings.embed_documents(docs)
        self.qdrant = QdrantVectorStore.from_documents(
            documents=[],
            url="http://localhost:6333",
            collection_name="my_documents",
            embedding= self.embeddings
        )

    def add_documents(self, docs):
        self.qdrant.add_documents(documents=docs)
        print("doc added")

    def search(self, query, k):
        all_results = []
        for queries in query:
            search_result = self.qdrant.similarity_search(queries , k)
            all_results.extend(search_result)

        unique_docs = []
        seen = set()

        for doc in all_results:
            if doc.page_content not in seen:
                unique_docs.append(doc)
                seen.add(doc.page_content)
        
        return unique_docs

class LLM:
    def __init__(self):
        load_dotenv()
        api = os.getenv('query')
        self.client = OpenAI(
            api_key= api,
            base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
        )   

    def Query(self, query):
        System_prompt =f"""You are a helpful and expert Ai Assistant at making different queries from a single query. 
Your work is to divide the User Query into 3 different queries.


Rules:
1. Query context should be the same; it should not be changed.
2. All the generated queries should be related to the user query.
3. Create only 3 different queries
4. Follow the strict JSON output as per Output schema.
5. Always perform one Step at a time and wait for next input
6. Carefully analyse the user query 

Output JSON Format:
   Output JSON Format:
{{
  "query1": "...",
  "query2": "...",
  "query3": "..."
}}
Example 1 :
    User Query: What is Machine Learning? 
    Output: {{"query1": "What is a machine ?","query2": "What is Learning ?", "query3": "What is Machine Learning?" }}
      

Example 2 :
    User Query: Give me summery of this youtube video 
    Output: {{"query1": "What topics are discussed in this YouTube video?","query2": "What information does this YouTube video provide?", "query3": "What is the overall explanation given in this YouTube video?" }}
    

Example 3: 
User query : make question from this video
Output :{{"query1": "What is the main topic explained in this video?","query2": "Important question in this video", "query3": "What important points or concepts are discussed in the video?" }}
 
Example 4:
User Query: Make 20 Question 
Output:{{"query1": "What are the Question covered in the given content","query2": "Create 20 questions for better understanding of the topic", "query3": "Create 20 Important questions" }}
 
Example are for reference it's not mean you have convert exactly same query or same output but remember always perform one Step at a time and wait for next input 

"""

        message = [{ "role": "system","content": System_prompt}]
        message.append({"role": "user","content": query})
        queries = []
        response = self.client.chat.completions.create(
        model="gemini-3-flash-preview",
        response_format={"type": "json_object"},
        messages= message
        )
        ai_response = response.choices[0].message.content
        message.append({"role":"assistant","content": ai_response})
        ai_response = json.loads(ai_response)
        queries = [ai_response['query1'],ai_response['query2'],ai_response['query3']]

        return queries
    
    def UserQuestion(self, context , User_question):
        System_prompt = f""" You are an expert AI assistant specialized in answering questions strictly based on a provided {context}.

Your task is to generate accurate, concise, and context-grounded answers.

Guidelines:
1. Use ONLY the provided context as your source of information.
2. Do NOT use any external knowledge, assumptions, or prior training. 
3. If the answer cannot be found in the transcript, respond with: "This question is not relevant to the provided video."
5. If the user still wants an answer beyond the transcript, ask: "This is outside the video context. Do you want me to answer based on my general knowledge?"
6. Only proceed with a general answer if the user explicitly says "yes".
7. Keep answers clear, precise, and easy to understand.
8. Do not hallucinate or infer missing details.
9. If the context is ambiguous or incomplete, say: "The transcript does not provide enough information to answer this question."

Output JSON Format:
{{
  "title": "...",
  "description": "...",
  "output": "..."
}}


Example 1:
User query: Ask question according to the video  
Output : 
{{
  "title": "Python / Data Structure Mock Interview Questions for Freshers",
  "description": "important questions from the analyzed video.",
  "output": [
    "What is Python?",
    "What are the main features of Python?",
    "What is a list in Python?",
    "What is the difference between list and tuple?",
    "What is dictionary in Python?",
    "What is set in Python?",
    "What is a data structure?",
    "What is stack?",
    "What is queue?",
    "What is LIFO and FIFO?",
    "What is list comprehension?",
    "What is lambda function?",
    "What is recursion?",
    "What is the difference between shallow copy and deep copy?",
    "What is exception handling?",
    "What are modules in Python?",
    "What is the difference between interpreter and compiler?",
    "What is dynamic typing in Python?",
    "What is inheritance in Python?",
    "What is polymorphism?"
  ]
}},

Example 2:
User query: what is python
Output : 
{{
"title": "What is Python",
  "description": "about python from the analyzed video.",
  "output": "Python is a high-level, interpreted, and general-purpose programming language known for its simple, readable syntax that emphasizes clarity and reduces maintenance costs. It is widely used for web development, data science, artificial intelligence, and automation, making it popular among beginners and professionals."
}}
"""

        response = self.client.chat.completions.create(
            model="gemini-3-flash-preview",
            response_format={"type": "json_object"},
            messages= [
                { "role": "system","content": System_prompt},
                {"role": "user","content": f"Context:\n{context}\n\nQuestion:\n{User_question}"}
            ]
        )
        try:
            data = json.loads(response.choices[0].message.content)
        except:
            return {
            "title": "Error",
            "description": "Invalid JSON response",
            "output": response.choices[0].message.content
            }

        return data


def get_video_id(url):
    if "youtu.be" in url:
        return url.split("/")[-1].split("?")[0]
    elif "youtube.com" in url:
        return parse_qs(urlparse(url).query)["v"][0]

while True:
    YT_video = input("Video link: ")
    video_id = get_video_id(YT_video)
    text = TranscriptLoader().load(video_id)
    chunk = Chunk().chunking(text)
    embbdding = VectorStore().add_documents(chunk)
    while True:
        query = input("what is the query : ")
        querys = LLM().Query(query)
        revent_chunks = VectorStore().search(querys,3)
        answer = LLM().UserQuestion(revent_chunks, query )
        print(answer)

# video = "https://youtu.be/55VasuxhzBk?si=IIW_9A4CJaEKlUnf"
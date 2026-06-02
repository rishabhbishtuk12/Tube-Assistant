from fastapi import FastAPI
from pydantic import BaseModel
from urllib.parse import urlparse, parse_qs
from loaders import transcript
from processing import chunker
from vectorstore import PineCone_OpenAI
from llm import generator
from fastapi.middleware.cors import CORSMiddleware


def get_video_id(url):
    if "youtu.be" in url:
        return url.split("/")[-1].split("?")[0]
    elif "youtube.com" in url:
        return parse_qs(urlparse(url).query)["v"][0]

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials = True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class VideoRequest(BaseModel):
    video_url: str

class AskRequest(BaseModel):
    query: str
    video_id: str

class SummaryRequest(BaseModel):
    video_id: str

class TranscriptRequest(BaseModel):
    video_id: str
    language: str 



video_store= {}

@app.post("/process-lang")
def process_lang(data: VideoRequest):
    try: 
        video_url = data.video_url
        video_id = get_video_id(video_url)
        # languages = transcript.TranscriptLoader().load_language(video_id)
        languages = [{
        "language": "English",
        "language_code": "kldfhlkfh"
    }]

        return {
            "video_id": video_id,
            "language":languages
        }
    except Exception as e:
        return {"error": str(e)}

@app.post("/fetch-transcript")
def process_video(data: TranscriptRequest):
    try:
        video_id = data.video_id
        language = data.language
        text = transcript.TranscriptLoader().load_transcript(video_id, lan=[language])
        doc = transcript.TranscriptLoader().convert_to_documents(text, video_id)
        PineCone_OpenAI.OpenAIVectorStore()._upload_documents(doc)
        return {"message": "Transcript loaded"}

    except Exception as e:
        return {"error": str(e)}
    
@app.post("/ask")
def ask_question(data: AskRequest):
    try:
        text = video_store.get(data.video_id, "")

        if not text:
            return {"output": "No transcript found"}

        # simple answer (you will replace with LLM later)
        return {
            "output": f"Answer based on video: {data.query}"
        }

    except Exception as e:
        return {"output": str(e)}


@app.get("/languages")
def get_languages():
    return

# 🚀 3. SUMMARY
@app.post("/summary")
def get_summary(data: SummaryRequest):
    try:
        # text = video_store.get(data.video_id, "")

        # if not text:
            # return {"summary": "No data found"}

        # simple summary (replace later with AI)
        return {
            
            "summary": "🚀 Overview:\nThis video demonstrates how AI can convert videos into interactive knowledge systems.\n\n📌 Key Concepts:\n• Retrieval-based AI improves accuracy\n• Summaries reduce time consumption\n• Chat-based interaction replaces passive watching\n\n🧠 Insights:\nThe product should feel like a research assistant, not just a chatbot.\n\n🎯 Conclusion:\nAI-powered video tools can significantly enhance learning by making content searchable, interactive, and easy to understand."

            # "summary": text[:500] + "..."
        }

    except Exception as e:
        return {"summary": str(e)}

# while True:
#     YT_video = input("Video link: ")
#     # lan = input("language")
#     video_id = get_video_id(YT_video)
#     text = transcript.TranscriptLoader().load(video_id)
#     print(text)
#     group_of_text =transcript.TranscriptLoader().group_text(text)
#     doc = transcript.TranscriptLoader().convert_to_documents(group_of_text, video_id)
#     # chunk = chunker.Chunk().chunking(doc)
#     print(doc)


#     qdrant_store.VectorStore().add_documents(doc)

#     while True:
#         query = input("what is the query : ")
#         queries = generator.LLM().Query(query)
#         relevant_chunks = qdrant_store.VectorStore().search(queries, video_id, 3)
#         answer = generator.LLM().UserQuestion(relevant_chunks, query )
#         print(answer)

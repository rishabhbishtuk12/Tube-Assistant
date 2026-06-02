from youtube_transcript_api import YouTubeTranscriptApi
from langchain_core.documents import Document
import re 
from loaders import transcript
from vectorstore import PineCone_OpenAI
from llm import open

video_id  = "3jS_yEK8qVI"

# ytt_api = YouTubeTranscriptApi()
# transcript_list = ytt_api.fetch(video_id)
# language_code = [{lang.language : lang.language_code} for lang in transcript_list]
# print(language_code)
# all requests done by ytt_api will now be proxied using the defined proxy URLs
# language = [input("language: ")]

# print(transcript_list)

# text = transcript.TranscriptLoader().load_transcript(video_id, lan=["en"])
# print(text)
while True:
        query = input("what is the query : ")
        context = PineCone_OpenAI.OpenAIVectorStore(video_id).search(query)
        ans = open.UserQuestion(context, query)
        print(ans)

# doc = transcript.TranscriptLoader().convert_to_documents(text, video_id)
# PineCone_OpenAI.OpenAIVectorStore(video_id)._upload_documents(doc)

# print(transcript)
# text = " ".join([item["text"] for item in transcript])
# startTime = transcript[0]["start"]
#
# pattern = r'(\[[^\]]|\s*\[[^\]]+\])'
# parts = re.split(pattern, text)

# print(parts)
# cleaned = []

# for i in range(1, len(parts), 2):
#     speaker = parts[i].strip("- ").strip()
#     dialogue = parts[i + 1].strip().replace("\n", " ").replace(" - ", "(pause) ").replace(" -","") if i + 1 < len(parts) else ""

#     cleaned.append({
#         "speaker": speaker,
#         "text": dialogue
#     })
# print(cleaned)
# print()
# docs= []

# for item in cleaned:
#     doc = Document(
#     page_content=item["text"],
#         metadata={
#             "video_id": video_id,
#             "speaker": item["speaker"]
#         }
#         )
#     docs.append(doc)
# print(docs)
# print(cleaned)

# raw_data = transcript.to_raw_data()
# print(transcript)

# self.cache[video_id] = raw_data


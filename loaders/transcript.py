from youtube_transcript_api import YouTubeTranscriptApi
from langchain_core.documents import Document
import re
class TranscriptLoader:

    def __init__(self):
        self.cache = {}

    def load_language(self, video_id):
        try:
            ytt_api = YouTubeTranscriptApi()
            transcript_list = ytt_api.list(video_id)
            language = [[{"name" : lang.language}, {"code": lang.language_code}] for lang in transcript_list]
            
            return language
        
        except Exception as e:
                    return f"An error occurred: {e}"
        
            

    def load_transcript(self, video_id, lan):
        if video_id in self.cache :
            # Retrieve the transcript if present in the cache
            return self.cache [video_id]

        else: 
            try:
                # Retrieve the transcript
                ytt_api = YouTubeTranscriptApi()
                transcript_list = ytt_api.list(video_id)
                transcript = transcript_list.find_transcript(lan).fetch()
                # print(transcript)
                raw_data = transcript.to_raw_data()

                self.cache[video_id] = raw_data

                clear_text = self.group_text(raw_data)
                return clear_text

            except Exception as e:
                return f"An error occurred: {e}"


    @staticmethod
    def group_text(raw_data ):
        text = " ".join([item["text"] for item in raw_data])
        grouped = []

        pattern = r'(\[[^\]]|\s*\[[^\]]+\])'
        parts = re.split(pattern, text)


        for i in range(1, len(parts), 2):
            speaker = parts[i].strip("- ").strip()
            dialogue = parts[i + 1].strip().replace("\n", " ").replace(" - ", "(pause) ").replace(" -","") if i + 1 < len(parts) else ""

            grouped.append({
                "speaker": speaker,
                "text": dialogue
            })

        return grouped
    
    
    def convert_to_documents(self, grouped, video_id):
        docs= []

        for item in grouped:
            doc = Document(
                page_content=item["text"],
                metadata={
                    "video_id": video_id,
                    "speaker": item["speaker"]
                }
            )
            docs.append(doc)

        return docs 
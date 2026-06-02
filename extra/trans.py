from youtube_transcript_api import YouTubeTranscriptApi
from urllib.parse import urlparse, parse_qs

def get_video_id(url):
    if "youtu.be" in url:
        return url.split("/")[-1].split("?")[0]
    elif "youtube.com" in url:
        return parse_qs(urlparse(url).query)["v"][0]


def transcript_Of_Video(video_id):

    try:

        ytt_api = YouTubeTranscriptApi()
        transcript_list = ytt_api.fetch(video_id)
        
        # language_code = []
        print(transcript_list)
        for snippet in transcript_list:
            print(snippet.text)
    
        # ytt_api.fetch(video_id)


        # for lang in transcript_list:
        #     language_code.append(lang.language_code)
        # transcript = transcript_list.find_transcript(language_code).fetch()

        # for snippet in transcript:
        #     yt_subtitle = yt_subtitle + snippet.text 
           
        return "done"

    except Exception as e:
        return f"An error occurred: {e}"




url = "https://youtu.be/NHk7scrb_9I?si=TEAvddNcAqRtWlx5"
video_id = get_video_id(url)
trans = transcript_Of_Video(video_id)
print(trans)
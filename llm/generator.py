from openai import OpenAI
import json
import os
from dotenv import load_dotenv
from utils import helpers



class LLM:
    def __init__(self):
        load_dotenv()
        api = os.getenv('query')
        self.client = OpenAI(
            api_key= api,
            base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
        )   

    def Query(self, query):
        System_prompt = helpers.Query_prompt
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
        System_prompt = helpers.GenerateSystemPrompt(context)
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
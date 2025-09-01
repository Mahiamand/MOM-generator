#Code to generate the transcription in text format.......

import json
from html2docx import html2docx
import datetime
from openai import OpenAI

import os
import requests
from django.conf import settings
from bs4 import BeautifulSoup
from docx import Document

def transcribe(path):
    url = "https://speech.vitelglobal.com/api/speech-to-text/"
    files = [("audio_file", (path, open(path, "rb"), "audio/mpeg"))]
    result = requests.request("POST", url, files=files, verify=False, timeout=3600)
    result = result.text
    return generate_mom_with_openai_api(result=result)

def generate_mom_with_openai_api(result):
    transcription_text = json.loads(result)
    transcription_text = transcription_text.get("response")
    client = OpenAI(api_key="your_api_key_here")
    response = client.chat.completions.create(
        model="gpt-4o",
        temperature=0.7,
        messages=[
            {"role": "system", "content": "Generate my response as a html code "},
         {"role": "system", "content": "You are a specialized business analyst and a powerful assistant, skilled in creating detailed minutes of meetings based on provided transcriptions, accurately capturing all discussed points and names in HTML code without  CSS format."},
            {
                "role": "system",
                "content": """Create detailed minutes of the meeting from the given transcript in the following format. Ensure all spellings are correct throughout :
                        1.Agenda: Detailed list of discussed items presented in bullet points.
                        2.Meeting Summary:Write a comprehensive paragraph summarizing all key points discussed in the meeting, including important discussions, decisions made, insights, and conclusions.
                        3.Action Items : List all action items for each individual mentioned in the meeting transcript. Provide clear, detailed tasks for each individual, including deadlines and specific instructions. If a person's name is not mentioned, use "Team member" as a placeholder.
                            Format:
                                *Name:
                                    Task 1 ( specific instructions and deadlines else nothing!!)
                                    Task 2 ( specific instructions and deadlines else nothing!!)
                                    Task 3 ( specific instructions and deadlines else nothing!!)
                                *Name:               
                                    Task 1 ( specific instructions and deadlines else nothing!!)
                                    Task 2 ( specific instructions and deadlines else nothing!!)
                                *Team member (if no name is available):               
                                    Task 1 ( specific instructions and deadlines else nothing!!)
                                    Task 2 ( specific instructions and deadlines else nothing!!)
                        """
            },
           
            {"role": "user", "content": result}
        ]
    )
    generated_mom = response.choices[0].message.content
    soup = BeautifulSoup(generated_mom, 'html.parser')
    first_h1 = soup.find('title')
    if first_h1:
        first_h1.decompose()
# Remove style tag to prevent it from being included in the body text
    for style in soup.find_all('style'):
        style.decompose()

    cleaned_html_content = str(soup)
    result = cleaned_html_content.replace("```html", "").replace("```", "")
    print(result)
    docx_path = create_pdf_from_json(result)
    return docx_path, transcription_text  # Return both the docx path and the transcription text

def create_pdf_from_json(code):
    buf = html2docx(code, title="Meeting Summary")
    now = datetime.datetime.now()
    date_time_str = now.strftime("%Y-%m-%d_%H-%M-%S")
    file_name = f"meeting_summary_{date_time_str}.docx"
    file_path = os.path.join(settings.MEDIA_ROOT, 'pdfs', file_name)
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    with open(file_path, "wb") as fp:
        fp.write(buf.getvalue())
    return file_path



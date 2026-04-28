import PyPDF2
import ebooklib
from ebooklib import epub
from bs4 import BeautifulSoup
import os
from openai import OpenAI
from dotenv import load_dotenv
load_dotenv()


client = OpenAI()

def translate_text(text, target_language):
    prompt = f"Translate the following text to {target_language}:\n\n{text}"

    response = client.chat.completions.create(
        model="gpt-4.1",
        messages=[
            {"role": "system", "content": "You are a translation assistant."},
            {"role": "user", "content": prompt}
        ]
    )

    return response.choices[0].message['content']


def extract_text_from_pdf(file_path):
    try:
        text = ""
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        return text.strip()
    except Exception as e:
        print(f"Error extracting PDF text: {str(e)}")
        return ""

def extract_text_from_epub(file_path):
    try:
        book = epub.read_epub(file_path)
        text = ""
        
        for item in book.get_items():
            if item.get_type() == ebooklib.ITEM_DOCUMENT:
                content = item.get_content()
                soup = BeautifulSoup(content, 'html.parser')
                text += soup.get_text() + "\n"
        
        return text.strip()
    except Exception as e:
        print(f"Error extracting EPUB text: {str(e)}")
        return ""

def extract_text_from_txt(file_path):
    try:
        encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
        
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as file:
                    return file.read()
            except UnicodeDecodeError:
                continue
        
        return ""
    except Exception as e:
        print(f"Error reading text file: {str(e)}")
        return ""

def extract_text(file_path, file_type):
    file_type = file_type.lower()
    
    if file_type == 'pdf':
        return extract_text_from_pdf(file_path)
    elif file_type == 'epub':
        return extract_text_from_epub(file_path)
    elif file_type in ['txt', 'text']:
        return extract_text_from_txt(file_path)
    else:
        return ""

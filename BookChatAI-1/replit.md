# AI Reading Assistant

## Overview
A Flask-based web application that allows users to upload books (PDF, EPUB, TXT) and chat with an AI reading assistant powered by OpenAI GPT-4o-mini. The application supports multiple languages (English, Hindi, Tamil) and includes text-to-speech functionality.

## Recent Changes
- **2025-11-10**: Initial project setup with Flask, SQLAlchemy, OpenAI integration
- Database: SQLite with SQLAlchemy ORM
- Authentication: Simple login system (demo: admin/1234)

## Features
- 🧾 Upload and manage books (PDF, EPUB, TXT)
- 💬 Chat with AI about uploaded books
- 🌐 Multilingual support (English, Hindi, Tamil)
- 🔊 Text-to-speech playback using gTTS
- 🧠 Powered by OpenAI GPT-4o-mini
- 💾 SQLite database
- 🔐 Simple authentication

## Project Architecture
- **Backend**: Flask + SQLAlchemy + OpenAI API
- **Frontend**: HTML/CSS/JavaScript with Bootstrap
- **Database**: SQLite
- **File Processing**: PyPDF2 (PDF), ebooklib (EPUB), text files
- **TTS**: gTTS (Google Text-to-Speech)

## Project Structure
```
/
├── app.py              # Main Flask application
├── models.py           # SQLAlchemy database models
├── utils.py            # Utility functions for text extraction
├── templates/          # HTML templates
├── static/             # CSS, JS, audio files
├── uploads/            # Uploaded book files
└── requirements.txt    # Python dependencies
```

## User Preferences
- None specified yet

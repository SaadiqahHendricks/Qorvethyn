
# QORVETHYN

A personal AI assistant powered by Google's Gemini API.

## Features

- AI-powered conversations
- Conversation history saved locally
- Create, rename, delete and export conversations
- Long-term memory management
- Memory suggestions with user approval
- PDF, DOCX and TXT document reading
- Dark-themed responsive interface
- Local SQLite databases

## Requirements

- Python 3.11 or later
- Google Gemini API key
- Internet connection for AI responses

## Installation

1. Open the project folder in VS Code.
2. Create and activate a virtual environment.
3. Install dependencies:

   pip install -r requirements.txt

4. Create a `.env` file in the project root.
5. Add your Gemini API key to the environment file.

## Starting Qorvethyn

From the project root, activate the virtual environment and run:

    python app/web_app.py

Open the following address in your browser:

    http://127.0.0.1:5000

## Data Storage

Conversations and memories are stored locally in SQLite databases inside the `data` folder.

Manual backups are stored in the `backups` folder.

## Privacy

The application runs locally on the computer. Messages and uploaded document text are sent to Google's Gemini API to generate AI responses.

Never share your `.env` file or API key.

## Supported Documents

- PDF
- DOCX
- TXT

Maximum upload size: 5 MB.

## Project Status

Qorvethyn Version 1.0 – Initial working version.

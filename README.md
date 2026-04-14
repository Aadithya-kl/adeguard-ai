# ADEGuard AI

AI-powered threat detection and analysis system designed to identify suspicious patterns using NLP and rule-based filtering.

## Features
- Text-based threat detection using regex and NLP techniques
- Real-time analysis pipeline
- Lightweight and fast backend
- Modular architecture for scalability

## Tech Stack
- Python
- FastAPI
- Regex-based NLP processing
- JavaScript (Frontend)

## Project Structure
backend/ - API and processing logic  
ui/ - frontend interface  
src/ - core modules  

## Setup

```bash
git clone https://github.com/yourusername/adeguard-ai.git
cd adeguard-ai
pip install -r requirements.txt
uvicorn app:app --reload

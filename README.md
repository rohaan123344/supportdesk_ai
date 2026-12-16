
# SupportDesk AI

## Intelligent AI Customer Support System

SupportDesk AI is an AI-powered customer support application designed for online stores.

## Main Features

- AI-powered customer chatbot
- Retrieval-Augmented Generation (RAG)
- Knowledge document retrieval
- Customer order lookup
- Support ticket creation
- Ticket status checking
- SQLite database
- Business dashboard
- Activity logging
- Automated testing

## Technologies

- Python
- Streamlit
- Groq API
- ChromaDB
- Sentence Transformers
- SQLite
- Pandas

## Installation

Clone or download the project.

Create a virtual environment:

python -m venv venv

Activate it:

Windows:
venv\Scripts\activate

Install dependencies:

pip install -r requirements.txt

Configure the .env file with your Groq API key.

## Database Setup

python database.py

Generate demo records if required:

python data/seed_data.py

## Build Knowledge Base

python retrieval.py

## Run Application

streamlit run app.py

## Run Tests

python -m unittest discover -s tests -v

## Project Purpose

The purpose of SupportDesk AI is to demonstrate how AI agents, RAG, databases and business tools can work together to automate customer support.

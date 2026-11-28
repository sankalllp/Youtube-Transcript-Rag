# YouTube Transcript RAG

A Python-based RAG (Retrieval-Augmented Generation) application that lets users ask questions about YouTube videos and get answers based on their transcripts.

## Features

- Fetches transcripts directly from YouTube videos.
- Splits transcripts into smaller chunks for better retrieval.
- Generates embeddings using `all-MiniLM-L6-v2`.
- Uses FAISS for similarity-based retrieval.
- Uses Groq LLM to generate answers from the retrieved context.
- Provides an interactive interface using Streamlit.

## Tech Stack

- Python
- LangChain
- Streamlit
- Hugging Face Embeddings
- FAISS
- Groq API
- YouTube Transcript API

## Setup

1. Clone the repository:

   ```bash
   git clone https://github.com/sankalllp/Youtube-Transcript-Rag.git
   ```

2. Navigate to the project folder:

   ```bash
   cd Youtube-Transcript-Rag
   ```

3. Create and activate a virtual environment:

   ```bash
   python -m venv myenv
   ```

4. Install the required dependencies:

   ```bash
   pip install -r reqs.txt
   ```

5. Create a `.env` file in the project directory and add your Groq API key:

   ```env
   GROQ_API_KEY=your_api_key_here
   ```

## Run the Application

```bash
streamlit run appupdated.py
```

Enter a YouTube video URL and ask questions related to its content.

## Note

The application uses YouTube transcripts to generate answers. Videos without accessible transcripts may not work.

This project was built as a hands-on learning project to explore LangChain, embeddings, vector databases, and RAG-based applications.

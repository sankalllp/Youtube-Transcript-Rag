import os
import requests
import warnings

warnings.filterwarnings("ignore")

from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEmbeddings
from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_groq import ChatGroq 
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import (
    RunnableParallel,
    RunnablePassthrough,
    RunnableLambda,
)
from langchain_core.output_parsers import StrOutputParser

load_dotenv()


# ==========================================
# Helper Function
# ==========================================

def format_text(retrieved_docs):
    context_text = "\n\n".join(doc.page_content for doc in retrieved_docs)
    return context_text


# ==========================================
# Main RAG Function
# ==========================================

def get_answer(video_id, question):

    api_groq = os.getenv("GROQ_API_KEY")
    hf_token = os.getenv("HF_TOKEN")

    # ==========================================
    # Indexing: 1. Document Uploading
    # ==========================================

    try:
        transcript_list = YouTubeTranscriptApi().fetch(video_id)
        transcript = " ".join(lines.text for lines in transcript_list)

        if not transcript.strip():
            raise ValueError("Transcript is empty")

        print("Transcript created successfully.")

    except TranscriptsDisabled:
        raise RuntimeError("Error: Transcript is Disabled")

    except Exception as e:
        raise RuntimeError(f"Error: Unexpected system error occurred: {e}")

    # ==========================================
    # Indexing: 2. Chunking
    # ==========================================

    try:
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=700,
            chunk_overlap=150
        )

        chunks = splitter.create_documents([transcript])

        if not chunks:
            raise ValueError("No chunks were generated.")

        print(f"Chunks created successfully and the length is: {len(chunks)}.")

    except Exception as e:
        raise RuntimeError(f"Error during chunking: {e}")

    # ==========================================
    # Embedding
    # ==========================================

    try:
        embedding = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )

        print("Embedding model created successfully.")

    except Exception as e:
        raise RuntimeError(f"Unexpected error found: {e}")

    # ==========================================
    # VectorDB
    # ==========================================

    try:
        vector_store = FAISS.from_documents(chunks, embedding)

        print("Vector Store created successfully.")

    except Exception as e:
        raise RuntimeError(f"Unexpected error occurred: {e}")

    # ==========================================
    # Retrieval
    # ==========================================

    try:
        retriever = vector_store.as_retriever(
            search_type="similarity",
            search_kwargs={"k": 4}
        )

        retriever1 = vector_store.as_retriever(
            search_type="mmr",
            search_kwargs={
                "k": 4,
                "fetch_k": 10,
                "lambda_mult": 0.5
            }
        )

        print("Retriever created successfully.")

        result = vector_store.similarity_search_with_score(
            question, k=4
        )

    except Exception as e:
        raise RuntimeError(f"Error creating retriever: {e}")

    try:
        # retrieved_docs = retriever.invoke(question)

        retrieved_docs = [
            doc for doc, score in result
        ]

        if not retrieved_docs:
            raise ValueError("No relevant documents found.")

        print(f"Successfully retrieved {len(retrieved_docs)} chunks.")

    except Exception as e:
        raise RuntimeError(f"Retrieval error: {e}")

    # ==========================================
    # Augmentation
    # ==========================================

    api_groq = os.getenv("GROQ_API_KEY")

    try:
        llm = ChatGroq(
            model="openai/gpt-oss-120b",
            temperature=0.2,
            api_key=api_groq
        )

        print("Groq LLM initialized successfully.")

    except Exception as e:
        raise RuntimeError(f"LLM initialization error: {e}")

    try:
        prompt = PromptTemplate(
            template="""
            You are a helpful assistant.
            Answer ONLY from the provided transcript context.
            If the context is insufficient, just say you don't know.

            {context}
            Question: {question}
            """,
            input_variables=["context", "question"],
        )

        print("Prompt created successfully.")

    except Exception as e:
        raise RuntimeError(f"Error occurred: {e}")

    # ==========================================
    # Generation
    # ==========================================

    try:
        parallel_chain = RunnableParallel({
            "question": RunnablePassthrough(),
            "context": RunnableLambda(
                lambda x: format_text(retrieved_docs)
            ),
        })

        parser = StrOutputParser()

        chain = parallel_chain | prompt | llm | parser

        print("RAG chain created successfully.")

    except Exception as e:
        raise RuntimeError(f"Error creating RAG chain: {e}")

    try:
        final_ans = chain.invoke(question)

        print("\nQuestion:", question)
        print("\nAnswer:", final_ans)

    except Exception as e:
        raise RuntimeError(f"Error executing RAG chain: {e}")

    # ==========================================
    # Display Retrieved Chunks & Scores
    # ==========================================

    # print("\n========== RETRIEVED CHUNKS & SCORES ==========")

    # for i, (doc, score) in enumerate(result):
    #     print(f"\nChunk {i+1}")
    #     print(f"Distance Score: {score}")
    #     print(doc.page_content)

    return final_ans, result
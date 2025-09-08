import os

import pandas as pd
import chromadb
from chromadb.utils import embedding_functions
from groq import Groq
from pathlib import Path
from dotenv import load_dotenv


load_dotenv()

faq_csv_path = Path(__file__).parent / "resources/faq_data.csv"
chroma_client = chromadb.Client()
collection_name_fqa = "faqs"
groq_client = Groq()


# # Text to vector
# ef = embedding_functions.SentenceTransformerEmbeddingFunction(
#     model_name='all-distilroberta-v1'
# )


def add_faq_data(path):
    if collection_name_fqa not in chroma_client.list_collections():
        print("Adding FAQ data in Chromadb...")
        # Create Collection
        collection = chroma_client.get_or_create_collection(
            name=collection_name_fqa,
            # embedding_function=ef,
        )

        # Get data & add in VDB
        df = pd.read_csv(path)
        docs = df['question'].to_list()
        metadata = [{'answer': ans} for ans in df['answer'].to_list()]
        ids = [f"id_{i}" for i in range(len(docs))]
        collection.add(
            documents=docs,
            metadatas=metadata,
            ids=ids,
        )
        print(f"FAQ Data added successfully in collection {collection_name_fqa}.")
    else:
        print(f"Collection {collection_name_fqa} is already exist.")


def get_relevant_qa(query):
    collection = chroma_client.get_collection(collection_name_fqa)
    result = collection.query(
        query_texts=[query],
        n_results=2,
    )
    return result


def faq_chain(query):
    # Get context from VDB by semantic search
    result = get_relevant_qa(query)
    context = ''.join([r.get('answer') for r in result['metadatas'][0]])

    # Get final human readable answer
    answer = get_answer(query, context)
    return answer


def get_answer(query, context):
    prompt = f'''
    Given the 'question' and 'context' below, generate the answer based on the context only.
    If you don't find the relevant answer inside the context, then give - "I don't know".
    Try to understand question of human crazy langauge.
    Please, don't make things up.
    
    Question: {query}
    
    Context: {context}
    '''

    chat_answer = groq_client.chat.completions.create(
        model=os.environ['GROQ_MODEL'],
        messages=[
            # {"role": "system", "content": "You are a helpful assistant that answers FAQs."},
            {"role": "user", "content": prompt}
        ]
    )

    return chat_answer.choices[0].message.content


if __name__ == "__main__":
    print()
    # add_faq_data(faq_csv_path)
    #
    # query = "Can i do cash on delivery payment"  # "What payment methods are accepted"
    # answer = faq_chain(query)
    # print(answer)



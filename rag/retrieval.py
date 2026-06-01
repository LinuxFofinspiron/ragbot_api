import os
from dotenv import load_dotenv
from rag import embeddings
from llm import generate_response, model

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_classic.chains.conversational_retrieval import ConversationalRetrievalChain 

# Load variables from .env into the system's environment variables
load_dotenv()

# Access the variables
api_key = os.getenv("API_KEY")
db_url = os.environ.get("DATABASE_URL")

print(f"API Key: {api_key}")


vector_store = Chroma(
    collection_name=os.getenv("CHROMA_COLLECTION"),
    embedding_function=embeddings,
    persist_directory='./vectorstore',
)

retriever = vector_store.as_retriever()


def retrieve(query, k=3):
    results = vector_store.similarity_search(query=query, k=k)
    return results


def retrieval_qa(query):
    retrieved_docs = retrieve(query=query, k=3)
    # Here you would typically pass the retrieved_docs to a language model for generating an answer
    # Prompt for retrieval-augmented generation
    prompt = f"Use the following retrieved documents to answer the question:\n\n{retrieved_docs}\n\nQuestion: {query}\nAnswer:"
    response = generate_response(prompt)
    return response
    

if __name__ == "__main__":
    # document_1 = Document(page_content="The moon is round and beautiful.", metadata={"baz": "bar"})
    # document_2 = Document(page_content="The sun is bright and warm and largest body in the solar system.", metadata={"bar": "baz"})
    # document_3 = Document(page_content="Jupiter is the largest planet in our solar system.", metadata={"foo": "bar"})

    # documents = [document_1, document_2, document_3]
    # ids = ["1", "2", "3"]
    # vector_store.add_documents(documents=documents, ids=ids)
    # query = "What does a timestamp server do in bitcoin?"
    # results = retrieval_qa(query=query)
    results = chain.run("What does a timestamp server do in bitcoin?")
    print(results)
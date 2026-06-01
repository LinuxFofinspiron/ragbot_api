import os
from dotenv import load_dotenv
from openrouter import OpenRouter
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate
from langchain_classic.chains.conversational_retrieval.base import ConversationalRetrievalChain
from langchain_classic.memory.buffer import ConversationBufferMemory

try:
    from rag.rag import embeddings, model
except ImportError as e:
    from rag import embeddings, model

# Load variables from .env into the system's environment variables
load_dotenv()


# 1. Re-initialize your existing ChromaDB collection

vector_store = Chroma(
    collection_name=os.getenv("CHROMA_COLLECTION"),
    embedding_function=embeddings,
    persist_directory='./vectorstore',
)

# print(vector_store.get(limit=3))

# 1. Define the group of filenames allowed in the chat session - based on particular chatbot
allowed_files = ["project_specs.docx", "api_documentation.md", "release_notes.txt"]
allowed_files = ["./uploads/bitcoin.pdf"]  # For testing with the ingested PDF
# allowed_files = []

# 2. Configure the retriever using the $in operator
retriever = vector_store.as_retriever(
    search_kwargs={
        "k": 5,
        "filter": {"source": {"$in": allowed_files}}  # Changed "filename" to "source"
    }
)


# 3. Setup the Chat Model and Memory
llm = model

# Memory must map to "chat_history" and return messages
memory = ConversationBufferMemory(
    memory_key="chat_history", 
    return_messages=True
)



# 4. Initialize the Classic Conversational Retrieval Chain
qa_chain = ConversationalRetrievalChain.from_llm(
    llm=llm,
    retriever=retriever,
    memory=memory,
    # chain_type_kwargs={}
)


def delete_embeddings_for_file(filename):
    # Assuming the metadata field for filename is "source"
    try:
        vector_store._collection.delete(
            where={"source": filename}
        )
        
        os.remove(filename)  # Optionally delete the file from the uploads directory
        return f"Embeddings for {filename} deleted successfully.", 200
    except Exception as e:
        return f"Error deleting embeddings for {filename}: {str(e)}", 500

def converse(query, history, allowed_files=[]):
    # 1. Define the system prompt
    system_template = """You are a helpful AI assistant. Use the following pieces of context to answer the question. \
    If you don't know the answer, just say that you don't know, don't try to make up an answer.

    Context: {context}"""

    # 2. Build the ChatPromptTemplate
    messages = [
        SystemMessagePromptTemplate.from_template(system_template),
        HumanMessagePromptTemplate.from_template("{question}")
    ]
    qa_prompt = ChatPromptTemplate.from_messages(messages)
    
    retriever = vector_store.as_retriever(
        search_kwargs={
                "k": 5,
                "filter": {"source": {"$in": allowed_files}}  # Changed "filename" to "source"
            }
    )
        
    memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)

    qa_chain = ConversationalRetrievalChain.from_llm(
        llm=llm,
        retriever=retriever,
        memory=memory,
        combine_docs_chain_kwargs={"prompt": qa_prompt}
    )

    
    memory.load_memory_variables({"chat_history": history})
    try:
        response = qa_chain.invoke({"question": query})
        print("AI:", response["answer"])
        return response["answer"]
    except ValueError as e:
        return f"Error during conversation: NO DOCUMENTS FOUND IN VECTOR STORE FOR THE BOT"

if __name__ == "__main__":
    # Example conversation
    history = []
    query_1 = "What are the main topics discussed in the uploaded documents?"
    response_1 = converse(query_1, history, allowed_files=allowed_files)
    history.append({"role": "user", "content": query_1})
    history.append({"role": "assistant", "content": response_1})    
    # print("Current Conversation History:", history)
    print('Query 1:', query_1)
    print('Response 1:', response_1)
    print('-----------------------------------------------------------')

    query_2 = "summarize the main concepts in a concise manner"
    response_2 = converse(query_2, history, allowed_files=allowed_files)
    history.append({"role": "user", "content": query_2})
    history.append({"role": "assistant", "content": response_2})    
    # print("Updated Conversation History:", history)
    print('Query 2:', query_2)
    print('Response 2:', response_2)
    print('-----------------------------------------------------------')
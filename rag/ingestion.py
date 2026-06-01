import os
from rag.rag import embeddings

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter


# 2. Initialize the text splitter
# chunk_size: the maximum number of characters in a chunk
# chunk_overlap: the number of characters shared between consecutive chunks
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=100,
    length_function=len,
)

vector_store = Chroma(
    collection_name=os.getenv("CHROMA_COLLECTION"),
    embedding_function=embeddings,
    persist_directory='./vectorstore',
)


def ingest_pdf(file_path='./uploads/bitcoin.pdf'):
    try:
        loader = PyPDFLoader(file_path)
        documents = loader.load_and_split(text_splitter=text_splitter)
        ids = [str(i) for i in range(len(documents))]
        vector_store.add_documents(documents=documents, ids=ids)
        return {"message": "PDF ingested successfully.", "num_chunks": len(documents), 'success': True}
    except:
        return {"error": "Failed to ingest PDF. Please check the file path and try again.", 'success': False}








if __name__ == "__main__":
    # document_1 = Document(page_content="The moon is round and beautiful.", metadata={"baz": "bar"})
    # document_2 = Document(page_content="The sun is bright and warm and largest body in the solar system.", metadata={"bar": "baz"})
    # document_3 = Document(page_content="Jupiter is the largest planet in our solar system.", metadata={"foo": "bar"})

    # documents = [document_1, document_2, document_3]
    # ids = ["1", "2", "3"]
    # vector_store.add_documents(documents=documents, ids=ids)
    print(ingest_pdf())
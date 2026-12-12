from pathlib import Path
import rizzler.rag as rag
import rizzler.main as main

BASE_DIR = Path(__file__).resolve().parents[2]

embd_vector = rag.EmbeddingVector()
vectordb = rag.VectorDB("pdf_documents", str(BASE_DIR / "chroma_db"))
collection = vectordb.initialize_store()
if collection.count() == 0:
    data = rag.process(str(BASE_DIR / "documents"))
    chunk = rag.chunks(data)
    texts = [doc.page_content for doc in chunk]
    embeddings = embd_vector.addition(texts)
    vectordb.addition(chunk,embeddings)
llm = rag.ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0
)
Rag = rag.Ragretrieval(vectordb,embd_vector)

async def main(query:str):


    message = query
    answer = rag.rag_advance(message,Rag,llm)

    print("Results are",answer["answer"])
    return answer

async def life(query:str):
    answer = await main(query)
    return answer



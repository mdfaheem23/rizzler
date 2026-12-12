import rizzler.rag as rag
import rizzler.main as main

embd_vector = rag.EmbeddingVector()
vectordb = rag.VectorDB("pdf_documents", "/Users/mohammedfaheemk/Rizzler/chroma_db")
collection = vectordb.initialize_store()
if collection.count() == 0:
    data = rag.process("./documents")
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



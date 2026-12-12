from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer
from pathlib import Path
import chromadb
import uuid
from langchain_groq import ChatGroq
from dotenv import load_dotenv
import os
import numpy as np
from typing import List,Dict,Any,Tuple
load_dotenv() 

def process(location:str):
    all_docs = []
    pdf_loc = Path(location)
    documents = list(pdf_loc.glob("**/*.pdf"))

    for document in documents:
        loader = (PyPDFLoader(str(document)))
        pages = loader.load()

        for page in pages:
            page.metadata["file_name"] = document.name
            page.metadata['file_type'] = '.pdf'

        all_docs.extend(pages)
        print(f"\nTotal documents loaded: {len(all_docs)}")
    return all_docs

def chunks(documents:str,chunk_split=1000,chunk_overlap=100):
    split_text = RecursiveCharacterTextSplitter(
        chunk_size = chunk_split,
        chunk_overlap = chunk_overlap,
        length_function = len,
        separators=["\n\n","\n"," ",""]
    )
    chunks = split_text.split_documents(documents)
    return chunks

class EmbeddingVector:

    def __init__(self,model_name:str="all-MiniLM-L6-v2"):
        self.model_name = model_name
        self.model = None
        self._load_model()

    def _load_model(self):
        self.model = SentenceTransformer(self.model_name)

    def addition(self,texts):
        try:
            result = self.model.encode(texts,show_progress_bar=True)
        except Exception as e:
            print("The Error is ", e )
        return result

class VectorDB:

    def __init__(self,collection_name:str,persist_directory:str):
        self.collection_name = collection_name
        self.client = None
        self.collection = None
        self.persist_directory = persist_directory

    def initialize_store(self):
        try:
            os.makedirs(self.persist_directory,exist_ok=True)
            self.client = chromadb.PersistentClient(path=self.persist_directory)
            self.collection = self.client.get_or_create_collection(
            name = self.collection_name,
            metadata = {
                "description":"PDF Distribution for Health Care"}
            )
            return self.collection
        except Exception as e:
            print("The Error is e", e )
            raise


    def addition(self,documents,embedding:np.ndarray):
        if(len(documents)!=len(embedding)):
            raise ValueError("BOth the Documents are in Different Lengths ")

        ids = []
        metadatas = []
        document_text = []
        embedding_list = []

        for i,(doc,emb) in enumerate(zip(documents,embedding)):
            doc_id = f"doc_{uuid.uuid4().hex[:8]}_{i}"
            ids.append(doc_id)

            metadata = dict(doc.metadata)
            metadata['doc_index'] = i
            metadata['content_length'] = len(doc.page_content)
            metadatas.append(metadata)

            document_text.append(doc.page_content)
            embedding_list.append(emb.tolist())

        try:
            self.collection.add(
                ids = ids,
                embeddings = embedding_list,
                metadatas = metadatas,
                documents = document_text
                )

        except Exception as e:
            print("The Error is ", e )


class Ragretrieval:
    def __init__(self,vectorstore,embedding):
        self.vector_store = vectorstore
        self.embeddings = embedding

    def retrieve(self,query,top_k:int=3,score_threshold:float=0.0):
        query_embedding = self.embeddings.addition([query])[0]

        try:
            results = self.vector_store.collection.query(
                query_embeddings = [query_embedding.tolist()],
                n_results = top_k
            )
            retrieved_doc = []

            if results['documents'] and results['documents'][0]:
                documents = results['documents'][0]
                metadatas = results['metadatas'][0]
                distances = results['distances'][0]
                ids = results['ids'][0]

            for i,(doc_id,document,metadata,distance) in enumerate(zip(ids,documents,metadatas,distances)):

                similarity_score = 1 - distance
                if(similarity_score>=score_threshold):
                    retrieved_doc.append(
                        {
                        "id":doc_id,
                        "content":document,
                        "metadata":metadata,
                        "similarity_score":similarity_score,
                        "distance":distance,
                        "rank":i+1
                        }
                    )
                else:
                    print("No Document Found")
            return retrieved_doc
        except Exception as e:
            print("The Error is E",e)

def rag_advance(query,retriever,llm,top_k:int=5,min_score:int=0.0,return_context=False):

    results = retriever.retrieve(query,top_k,score_threshold=min_score)
    if not results:
        return {"answer":"No relevant context found","sources":[],"confidence":0,"context":''}

    #prepare content
    context = "\n\n".join([doc["content"]for doc in results])

    sources = [{
        'source':doc['metadata'].get('source_file',doc['metadata']),
        'page':doc['metadata'].get('page','unknown'),
        'score':doc['similarity_score'],
        'preview':doc['content'][:200]
    } for doc in results]

    confidence = max(doc['similarity_score']for doc in results)

    prompt = f'Use this above {context} documents as reference to answer the following use query {query} Give answer Strictly between 100-200 words'

    response = llm.invoke(prompt)

    output = {
        'answer':response.content,
        'sources':sources,
        'confidence':confidence
    }

    if return_context:
        output['context'] = context

    return output




import os, chromadb
from fastapi import FastAPI, Body, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import TypedDict
from langchain_chroma import Chroma
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, END

llm = ChatOpenAI(model="gpt-4.1", openai_api_key=os.getenv("OPENAI_API_KEY"))
embedding_model = OpenAIEmbeddings(model="text-embedding-3-small", openai_api_key=os.getenv("OPENAI_API_KEY"))
chroma_client = chromadb.HttpClient(host='chromadb', port=8000)

class GraphState(TypedDict):
    question: str
    job_id: str
    context: str
    answer: str

def retrieve_context(state):
    print("---RETRIEVING CONTEXT---")
    question, job_id = state["question"], state["job_id"]
    vectorstore = Chroma(client=chroma_client, collection_name=job_id, embedding_function=embedding_model)
    retriever = vectorstore.as_retriever(search_kwargs={"k": 3})
    docs = retriever.invoke(question)
    context = "\n\n".join(doc.page_content for doc in docs)
    return {"context": context}

def generate_answer(state):
    print("---GENERATING ANSWER---")
    question, context = state["question"], state["context"]
    prompt = ChatPromptTemplate.from_template(
        "You are an assistant for question-answering tasks. Use the following pieces of retrieved context to answer the question. If you don't know the answer, just say that you don't know. Use three sentences maximum and keep the answer concise.\n"
        "Question: {question}\nContext: {context}\nAnswer:"
    )
    rag_chain = prompt | llm
    answer = rag_chain.invoke({"question": question, "context": context})
    return {"answer": answer}

workflow = StateGraph(GraphState)
workflow.add_node("retrieve", retrieve_context)
workflow.add_node("generate", generate_answer)
workflow.set_entry_point("retrieve")
workflow.add_edge("retrieve", "generate")
workflow.add_edge("generate", END)
app_graph = workflow.compile()

# --- FastAPI App ---
app = FastAPI()

origins = [
    "http://localhost:3000", 
    "http://localhost:5173", 
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/chat")
def chat_with_doc(payload: dict = Body(...)):
    job_id, question = payload.get("job_id"), payload.get("question")
    if not all([job_id, question]):
        raise HTTPException(status_code=400, detail="job_id and question are required")
    inputs = {"question": question, "job_id": job_id}
    result = app_graph.invoke(inputs)
    return {"answer": result.get("answer")}
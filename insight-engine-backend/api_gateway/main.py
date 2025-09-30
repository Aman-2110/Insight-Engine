import pika, json, time, uuid, redis, requests
from fastapi import FastAPI, Body, HTTPException
from fastapi.middleware.cors import CORSMiddleware

# --- Setup Connections ---
redis_client = redis.Redis(host='redis', port=6379, db=0)
connection = None
while not connection:
    try:
        params = pika.ConnectionParameters('rabbitmq', heartbeat=600)
        connection = pika.BlockingConnection(params)
        print("API Gateway: Successfully connected to RabbitMQ!")
    except pika.exceptions.AMQPConnectionError:
        print("API Gateway: Could not connect to RabbitMQ, retrying in 5 seconds...")
        time.sleep(5)
channel = connection.channel()
channel.queue_declare(queue='docs_to_process')

# --- FastAPI App ---
app = FastAPI()

origins = [
    "http://localhost:3000", # Default for create-react-app
    "http://localhost:5173", # Default for Vite
    # Add your deployed frontend URL here when you have one
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/submit-url")
def submit_url(payload: dict = Body(...)):
    url = payload.get("url")
    if not url:
        return {"status": "error", "message": "URL not provided"}
    job_id = str(uuid.uuid4())
    redis_client.set(job_id, "PENDING")
    message = {"job_id": job_id, "url": url}
    channel.basic_publish(exchange='', routing_key='docs_to_process', body=json.dumps(message))
    return {"status": "ok", "job_id": job_id}

@app.get("/status/{job_id}")
def get_status(job_id: str):
    status = redis_client.get(job_id)
    if status:
        return {"job_id": job_id, "status": status.decode('utf-8')}
    else:
        return {"job_id": job_id, "status": "NOT_FOUND"}

@app.post("/chat/{job_id}")
def chat_with_doc(job_id: str, payload: dict = Body(...)):
    question = payload.get("question")
    if not question:
        raise HTTPException(status_code=400, detail="Question not provided")
    
    status = redis_client.get(job_id)
    if not status or status.decode('utf-8') != "DONE":
         raise HTTPException(status_code=404, detail="Document not ready for chat or not found.")

    try:
        chat_service_url = "http://chat_service:8001/chat"
        response = requests.post(chat_service_url, json={"job_id": job_id, "question": question})
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        raise HTTPException(status_code=503, detail=f"Could not connect to Chat Service: {e}")
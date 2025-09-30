import pika, time, json, redis, chromadb, os
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings

redis_client = redis.Redis(host='redis', port=6379, db=0)
chroma_client = chromadb.HttpClient(host='chromadb', port=8000)
embedding_model = OpenAIEmbeddings(model="text-embedding-3-small", openai_api_key=os.getenv("OPENAI_API_KEY"))
connection = None
while not connection:
    try:
        params = pika.ConnectionParameters('rabbitmq', heartbeat=600)
        connection = pika.BlockingConnection(params)
        print("Analysis Service: Successfully connected to RabbitMQ!")
    except pika.exceptions.AMQPConnectionError:
        print("Analysis Service: Could not connect, retrying...")
        time.sleep(5)
channel = connection.channel()
channel.queue_declare(queue='text_to_analyze')

def process_and_store_document(job_id, text):
    print(f"Starting analysis for job {job_id}.")
    redis_client.set(job_id, "ANALYZING")
    
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = text_splitter.split_text(text)
    print(f"Split text into {len(chunks)} chunks.")
    
    collection = chroma_client.get_or_create_collection(name=job_id)

    embeddings = embedding_model.embed_documents(chunks)
    print(f"Generated {len(embeddings)} embeddings using OpenAI.")

    collection.add(
        embeddings=embeddings,
        documents=chunks,
        ids=[f"chunk_{i}" for i in range(len(chunks))]
    )
    
    print(f"Finished storing embeddings for job {job_id}.")
    redis_client.set(job_id, "DONE")

def process_message(ch, method, properties, body):
    message = json.loads(body)
    job_id, text = message.get('job_id'), message.get('text')
    try:
        process_and_store_document(job_id, text)
    except Exception as e:
        print(f"Error during analysis for job {job_id}: {e}")
        redis_client.set(job_id, "FAILED_ANALYSIS")
    ch.basic_ack(delivery_tag=method.delivery_tag)

channel.basic_consume(queue='text_to_analyze', on_message_callback=process_message)
print(' [*] Analysis Service waiting for messages.')
channel.start_consuming()
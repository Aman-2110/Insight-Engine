import pika, time, json, requests, redis
from bs4 import BeautifulSoup

redis_client = redis.Redis(host='redis', port=6379, db=0)
connection = None
while not connection:
    try:
        params = pika.ConnectionParameters('rabbitmq', heartbeat=600)
        connection = pika.BlockingConnection(params)
        print("Ingestion Service: Successfully connected to RabbitMQ!")
    except pika.exceptions.AMQPConnectionError:
        print("Ingestion Service: Could not connect to RabbitMQ, retrying in 5 seconds...")
        time.sleep(5)
channel = connection.channel()
channel.queue_declare(queue='docs_to_process')
channel.queue_declare(queue='text_to_analyze')

def scrape_and_clean_text(url):
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        for script_or_style in soup(['script', 'style']):
            script_or_style.decompose()
        text = soup.get_text()
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        clean_text = '\n'.join(chunk for chunk in chunks if chunk)
        return clean_text
    except requests.RequestException as e:
        print(f"Error scraping {url}: {e}")
        return None

def process_message(ch, method, properties, body):
    message = json.loads(body)
    job_id = message.get('job_id')
    url = message.get('url')

    print(f" [✔] Received job {job_id} to process URL: {url}")
    redis_client.set(job_id, "INGESTING")
    
    cleaned_text = scrape_and_clean_text(url)
    if cleaned_text:
        next_message = {"job_id": job_id, "text": cleaned_text}
        channel.basic_publish(exchange='', routing_key='text_to_analyze', body=json.dumps(next_message))
        print(f" [✔] Job {job_id} done. Text sent for analysis.")
    else:
        print(f" [!] Job {job_id} failed. Could not scrape text.")
        redis_client.set(job_id, "FAILED_INGESTION")
    
    ch.basic_ack(delivery_tag=method.delivery_tag)

channel.basic_consume(queue='docs_to_process', on_message_callback=process_message)
print(' [*] Ingestion Service waiting for messages. To exit press CTRL+C')
channel.start_consuming()
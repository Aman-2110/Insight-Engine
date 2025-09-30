# Insight Engine

**An AI-powered document analysis platform that transforms any web article into an interactive, conversational knowledge base using a distributed microservices architecture.**

## Overview

Insight Engine is a full-stack, AI-native application built to demonstrate a modern, distributed backend system coupled with a responsive frontend. It allows a user to submit a URL of an online article through a React-based web interface. The backend then scrapes, cleans, and analyzes the content in the background, indexing it for semantic search.

Once processed, the user can "chat" with the document—asking complex questions, requesting summaries, and extracting key information in a conversational manner. The entire process is built on a scalable and resilient microservices architecture orchestrated with Docker.

## Key Features

* **Microservices Architecture:** A distributed network of independent services (API Gateway, Ingestion, Analysis, Chat) for scalability and resilience.
* **Asynchronous Processing:** Leverages a **RabbitMQ** message queue to handle long-running tasks like web scraping and AI analysis in the background without blocking the user.
* **Advanced AI Pipeline (RAG):** Implements a full **Retrieval-Augmented Generation (RAG)** pipeline using **LangChain** and the **OpenAI API** for both embedding and generation.
* **Stateful AI Agent:** The chat functionality is powered by **LangGraph**, creating a stateful, multi-step agent for more intelligent and context-aware responses.
* **Real-time Status Tracking:** Uses a **Redis** cache to provide instant feedback on the document processing status.
* **Vector Search:** Employs **ChromaDB** as a specialized vector database for high-speed semantic search of document content.
* **Containerized & Portable:** Fully containerized with **Docker** and orchestrated with **Docker Compose**, ensuring a consistent environment for development and deployment.

## Technology Stack

| Category            | Technology                   |
| ------------------- | ---------------------------- |
| **Frontend** | React, Vite, Tailwind CSS    |
| **Backend Framework** | Python, FastAPI              |
| **AI & ML** | LangChain, LangGraph, OpenAI |
| **Message Queue** | RabbitMQ                     |
| **Databases** | ChromaDB (Vector Store)      |
| **Caching** | Redis                        |
| **Infrastructure** | Docker, Docker Compose       |
| **API Protocols** | REST                         |

## Getting Started

Follow these instructions to get the project running on your local machine.

### Prerequisites

* [Docker](https://www.docker.com/products/docker-desktop/) and Docker Compose
* [Node.js](https://nodejs.org/) (v18 or higher)
* An [OpenAI API Key](https://platform.openai.com/api-keys)

### Setup & Installation

1.  **Clone the repository.**
2.  **Configure the Backend:**
    * Navigate to the `insight-engine-backend` directory.
    * Create a file named `.env` in this directory.
    * Open the `.env` file and add your secret key:
        ```
        OPENAI_API_KEY=sk-YourSecretKeyGoesHere
        ```
3.  **Configure the Frontend:**
    * Navigate to the `insight-engine-frontend` directory.
    * Install the necessary packages:
        ```bash
        npm install
        ```

### Running the Application

You'll need two separate terminals to run both the backend and frontend.

**Terminal 1: Start the Backend**

```bash
# Navigate to the backend directory
cd path/to/insight-engine-backend

# Build and start all backend services
docker-compose up --build
```

The backend API will be available at http://localhost:8000.

**Terminal 2: Start the Frontend**

```bash
# Navigate to the frontend directory
cd path/to/insight-engine-frontend

# Start the React development server
npm run dev
```
The frontend application will be running at http://localhost:5173.

### API Usage (Testing with curl)
1. Submit a URL for Analysis
This will return a job_id that you will use in the next steps.
```bash
curl -X POST http://localhost:8000/submit-url \
-H "Content-Type: application/json" \
-d '{"url": "[https://en.wikipedia.org/wiki/Microservices](https://en.wikipedia.org/wiki/Microservices)"}'
```
2. Check the Processing Status
Use the job_id from the previous step to poll the status. Wait until the status is "DONE".

```bash
curl http://localhost:8000/status/YOUR_JOB_ID
```
3. Chat with the Document
Once the job is done, you can ask questions about the content of the URL.

```bash
curl -X POST http://localhost:8000/chat/YOUR_JOB_ID \
-H "Content-Type: application/json" \
-d '{"question": "What are the benefits of a microservice architecture?"}'
```

```
Project Structure
project-root/
├── insight-engine-backend/
│   ├── .env                  # Stores secret keys
│   ├── docker-compose.yml    # Defines and orchestrates all services
│   ├── api_gateway/          # Handles user requests and routes to other services
│   ├── ingestion_service/    # Consumes URLs and scrapes web content
│   ├── analysis_service/     # Creates embeddings and stores them in ChromaDB
│   └── chat_service/         # Handles the RAG pipeline and chat logic
│
└── insight-engine-frontend/
    ├── src/                  # React source code
    ├── package.json          # Frontend dependencies
    └── vite.config.js        # Vite configuration
```

Future Improvements

[ ] Implement WebSockets for real-time status updates instead of polling.

[ ] Add User Authentication (JWT) to secure the API.

[ ] Support PDF Document Uploads in addition to URLs.

[ ] Add Conversational Memory to the chat agent.

[ ] Set up a Dead-Letter Queue (DLQ) in RabbitMQ for robust error handling.

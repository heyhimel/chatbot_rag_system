Technologies to Use:
-Backend Framework: Python (Django rest Framework).
-Database: PostgreSQL, for storing data and chat history.
-Authentication: Implement JWT-based authentication for user sessions.
-AI Model: Gemini 1.5 flash model.
-Background Tasks: celery to run background tasks.

Project overview:
This project is a backend-only AI chatbot system built with Django REST Framework.
It allows users to sign up and log in securely using JWT authentication.
Each conversation is stored in a PostgreSQL database, and users can view their chat history anytime.
The chatbot uses a Retrieval-Augmented Generation (RAG) pipeline, which first searches a knowledge base (stored in the database) and then generates a final response using the Google Gemini model.
If no relevant documents are found, the system falls back to a general AI response.
A background task system (Celery + Redis) runs housekeeping jobs, such as automatically deleting chat history older than 30 days.
The API exposes endpoints like /signup, /login, /chat, and /chat-history for seamless integration with any frontend or third-party service.
This makes the system extensible, scalable, and production-ready for real-world chatbot applications.

Postman API documentation:
Auth Required: All /chat/, /chat-history/, /ingest/

1.Signup
Endpoint: POST /auth/signup/
Headers:
Content-Type: apllication/json
Request Body (JSON):
{
  "username": "tanvir",
  "email": "tanvir@example.com",
  "password": "StrongPass123"
}
Response (201):
{
  "id": 1,
  "username": "tanvir",
  "email": "tanvir@example.com",
  "message": "User created successfully"
}

2.Login
Endpoint: POST /auth/login/
Headers:
Content-Type: apllication/json
Request Body (JSON):
{
  "username": "tanvir",
  "password": "StrongPass123"
}

Response (200):
{
  "access": "<jwt_access_token>",
  "refresh": "<jwt_refresh_token>"
}

3.Token refresh
Endpoint: POST /auth/token/refresh/
Headers:
Content-Type: apllication/json
Body:
{
  "refresh":"actual_token"
}

4.ingest message:
Endpoint: POST /ingest/
Headers:
Content-Type: apllication/json
Authorization: Bearer <jwt_access_token>
Body:
{
  "title": "RUET",
  "content": "Rajshahi University of Engineering & Technologuy shortly name as RUET. It is famous University in bangladesh. I studied here."
}

5.Start Chat / Send Message
Endpoint: POST /chat/
Headers:
Content-Type: apllication/json
Authorization: Bearer <jwt_access_token>
Request Body (JSON):
{
  "text": "Do you know the name Tanvir?"
}
Response (200):
{
  "chat_id": 2,
  "user_message": {
    "id": 10,
    "sender": "user",
    "text": "Do you know the name Tanvir?",
    "created_at": "2025-09-04T20:40:21.123Z"
  },
  "bot_message": {
    "sender": "bot",
    "text": "User asked: Do you know the name Tanvir?\n\nFound document: Tanvir Bio → My name is Tanvir, software engineer. I am from Bangladesh.\n\nAI Answer: ..."
  }
}

6.Chat History
Endpoint: GET /chat-history/
Headers:
Content-Type: apllication/json
Authorization: Bearer <jwt_access_token>
Response (200):

[
  {
    "id": 2,
    "created_at": "2025-09-04T20:38:12.456Z",
    "messages": [
      {
        "id": 10,
        "sender": "user",
        "text": "Do you know the name Tanvir?",
        "created_at": "2025-09-04T20:40:21.123Z"
      },
      {
        "id": 11,
        "sender": "bot",
        "text": "AI Answer: Tanvir is mentioned in the database...",
        "created_at": "2025-09-04T20:40:22.456Z"
      }
    ]
  }
]


Setup Instructions:
Rag_chatbot setup documentation:
1.activate venv
1.go to the project directory from cmd.
2.install all file from the requirements.txt
2.if you use windows os, install ubuntu through wsl.
3.install postgresql and create database in postgresql from cmd by typing:
	“createdb -U postgres rag_chatbot”

and create database index
CREATE INDEX knowledge_doc_search_idx
ON chatapp_knowledgedocument
USING GIN (to_tsvector('english', title || ' ' || content));

4.python manage.py makemigrations
5.python manage.py migrate
6.run this from command line from project directory.(background task for deleting old chat)
	celery –A rag_chatbot worker --loglevel=info --pool=solo
again from another terminal
celery –A rag_chatbot beat --loglevel=info --pool=solo
6.python manage.py runserver


Background Task Setup:
This project uses Celery with Redis to handle background tasks, specifically for periodic housekeeping such as deleting old chat history. The setup ensures that chat records older than a specified time (e.g., 30 days) are automatically removed without manual intervention.

Overview:
-Task Scheduler: Celery acts as the task queue and scheduler. Redis serves as the broker and backend to manage task queues and store task results.

-Housekeeping Task: A periodic task is defined to find and delete chat messages and sessions older than the specified cutoff period.

-Task Automation: Using Celery Beat, tasks are scheduled to run automatically at defined intervals (for example, once every day at midnight).

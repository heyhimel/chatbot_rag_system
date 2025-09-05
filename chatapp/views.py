from django.shortcuts import render
from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from django.utils import timezone
from .models import Chat, Message, KnowledgeDocument
from .serializers import ChatSerializer, MessageSerializer, KnowledgeDocumentSerializer
import requests
from django.contrib.postgres.search import SearchVector, SearchRank, SearchQuery
from django.db.models import Q
# Create your views here.

#  Retrieve chat history
class ChatHistoryView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        chats = Chat.objects.filter(user=user).order_by("-created_at")

        history = []
        for chat in chats:
            messages = Message.objects.filter(chat=chat).order_by("created_at")
            history.append({
                "chat_id": chat.id,
                "created_at": chat.created_at,
                "messages": MessageSerializer(messages, many=True).data
            })

        return Response(history)


# Gemini config
GEMINI_API_KEY = "AIzaSyDZp7-7yyoiYCJEIVdMPmXDGGlfJnk3K_w"
GEMINI_MODEL = "gemini-1.5-flash"

def retrieve_relevant_docs(query, top_k=2):
    search_query = SearchQuery(query, config="english")
    vector = (
        SearchVector("title", weight="A", config="english") +
        SearchVector("content", weight="B", config="english")
    )
    results = (
        KnowledgeDocument.objects
        .annotate(vector=SearchVector("title", "content", config="english"))
        .annotate(rank=SearchRank(vector, search_query))
        .filter(rank__gte=0.001)
        .order_by("-rank")[:top_k]
    )

    # fallback to ILIKE search
    if not results.exists():
        results = KnowledgeDocument.objects.filter(
            Q(title__icontains=query) | Q(content__icontains=query)
        )[:top_k]
    print(f"search result = {results}")
    return results

class ChatMessageView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        user = request.user
        text = request.data.get("text")

        if not text:
            return Response({"error": "Message text required"}, status=400)

        # Chat session create or fetch
        chat, created = Chat.objects.get_or_create(user=user)

        # Save user message
        user_msg = Message.objects.create(chat=chat, sender="user", text=text)

        # Step 1: Retrieve docs
        docs = retrieve_relevant_docs(text)
        print(f"relavant docs = {docs}")
        context_text = "\n\n".join([f"{doc.title}: {doc.content}" for doc in docs])

        # Step 2: Prompt creation
        if context_text:
            prompt = f"User asked: {text}\n\nRelevant info:\n{context_text}\n\nAnswer:"
        else:
            prompt = f"User asked: {text}\n\nNo relevant documents found. Please answer generally."

        print(f"prompt = {prompt}")
        # Step 3: Gemini API call
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
        headers = {"Content-Type": "application/json"}
        payload = {"contents": [{"parts": [{"text": prompt}]}]}

        try:
            response = requests.post(url, headers=headers, json=payload)
            response.raise_for_status()
            gemini_output = (
                response.json()
                .get("candidates", [{}])[0]
                .get("content", {})
                .get("parts", [{}])[0]
                .get("text", "")
            )
        except Exception as e:
            gemini_output = " Sorry, I could not generate a response right now."

        # Save bot response
        bot_msg = Message.objects.create(chat=chat, sender="bot", text=gemini_output)

        return Response({
            "chat_id": chat.id,
            "user_message": MessageSerializer(user_msg).data,
            "bot_message": MessageSerializer(bot_msg).data
        })



# Document Ingestion API
class KnowledgeDocumentCreateView(generics.CreateAPIView):
    queryset = KnowledgeDocument.objects.all()
    serializer_class = KnowledgeDocumentSerializer
    permission_classes = [permissions.IsAuthenticated]  # Only logged-in users can add

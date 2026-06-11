from typing import Any
from django.db.models import QuerySet
from rest_framework import status, permissions
from rest_framework.views import APIView
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.pagination import LimitOffsetPagination
from rest_framework.exceptions import ValidationError

from apps.ai_tutor.models import AIConversation, AIMessage, HintRequest, QueryAnalysis, LearningRecommendation
from apps.ai_tutor.services import AITutorService
from apps.ai_tutor.serializers import (
    AIConversationRequestSerializer,
    AIConversationResponseSerializer,
    AIChatRequestSerializer,
    AIChatResponseSerializer,
    AIHintRequestSerializer,
    AIHintResponseSerializer,
    AIQueryAnalysisRequestSerializer,
    AIQueryAnalysisResponseSerializer,
    AILearningRecommendationResponseSerializer,
    AIMessageSerializer
)


class AIConversationSessionView(APIView):
    """Initializes or retrieves an active AI Socratic conversation session for a level."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request: Request) -> Response:
        serializer = AIConversationRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        level_id = serializer.validated_data["level_id"]
        model = serializer.validated_data.get("model", "llama3")
        
        try:
            conversation = AITutorService.get_or_create_conversation(
                user=request.user,
                level_id=level_id,
                model=model
            )
            response_serializer = AIConversationResponseSerializer(conversation)
            return Response({
                "success": True,
                "data": response_serializer.data
            }, status=status.HTTP_200_OK)
        except PermissionError as e:
            return Response({
                "success": False,
                "error": {
                    "code": "ERR_LEVEL_LOCKED",
                    "message": str(e)
                }
            }, status=status.HTTP_400_BAD_REQUEST)
        except ValueError as e:
            return Response({
                "success": False,
                "error": {
                    "code": "ERR_NOT_FOUND",
                    "message": str(e)
                }
            }, status=status.HTTP_404_NOT_FOUND)


class AIChatView(APIView):
    """Sends a chat query to an active tutor session, responding in Socratic style."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request: Request) -> Response:
        serializer = AIChatRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        conversation_id = serializer.validated_data["conversation_id"]
        message = serializer.validated_data["message"]
        model = serializer.validated_data.get("model")
        
        try:
            reply_msg = AITutorService.generate_chat_response(
                conversation_id=str(conversation_id),
                message=message,
                model_override=model
            )
            response_serializer = AIChatResponseSerializer(reply_msg)
            return Response({
                "success": True,
                "data": response_serializer.data
            }, status=status.HTTP_200_OK)
        except ValueError as e:
            return Response({
                "success": False,
                "error": {
                    "code": "ERR_NOT_FOUND",
                    "message": str(e)
                }
            }, status=status.HTTP_404_NOT_FOUND)


class AIHintView(APIView):
    """Generates a progressive, tiered hint for a level, applying XP/coin deductions."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request: Request) -> Response:
        serializer = AIHintRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        level_id = serializer.validated_data["level_id"]
        tier = serializer.validated_data["tier"]
        unlock_method = serializer.validated_data["unlock_method"]
        model = serializer.validated_data.get("model", "llama3")
        
        try:
            hint_req = AITutorService.generate_hint(
                user=request.user,
                level_id=level_id,
                tier=tier,
                unlock_method=unlock_method,
                model=model
            )
            response_serializer = AIHintResponseSerializer(hint_req)
            return Response({
                "success": True,
                "data": response_serializer.data
            }, status=status.HTTP_200_OK)
        except ValueError as e:
            return Response({
                "success": False,
                "error": {
                    "code": "ERR_NOT_FOUND",
                    "message": str(e)
                }
            }, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            # Catch InsufficientFundsException from GamificationService
            if getattr(e, "default_code", None) == "ERR_INSUFFICIENT_FUNDS":
                return Response({
                    "success": False,
                    "error": {
                        "code": "ERR_INSUFFICIENT_FUNDS",
                        "message": str(e.detail if hasattr(e, "detail") else e)
                    }
                }, status=status.HTTP_400_BAD_REQUEST)
            raise e


class AIQueryAnalysisView(APIView):
    """Generates conceptual Socratic feedback on an incorrect sandbox query submission."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request: Request) -> Response:
        serializer = AIQueryAnalysisRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        submission_id = serializer.validated_data["submission_id"]
        conversation_id = serializer.validated_data.get("conversation_id")
        model = serializer.validated_data.get("model", "llama3")
        
        try:
            analysis = AITutorService.analyze_query(
                user=request.user,
                submission_id=str(submission_id),
                conversation_id=str(conversation_id) if conversation_id else None,
                model=model
            )
            response_serializer = AIQueryAnalysisResponseSerializer(analysis)
            return Response({
                "success": True,
                "data": response_serializer.data
            }, status=status.HTTP_200_OK)
        except ValueError as e:
            return Response({
                "success": False,
                "error": {
                    "code": "ERR_NOT_FOUND",
                    "message": str(e)
                }
            }, status=status.HTTP_404_NOT_FOUND)


class AILearningRecommendationsView(APIView):
    """Retrieves or triggers fresh AI curriculum recommendations for the user."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request: Request) -> Response:
        # Get active (incomplete) recommendations, ordered by latest
        recs = LearningRecommendation.objects.filter(
            user=request.user,
            is_completed=False
        ).order_by("-created_at")
        
        serializer = AILearningRecommendationResponseSerializer(recs, many=True)
        return Response({
            "success": True,
            "data": serializer.data
        }, status=status.HTTP_200_OK)

    def post(self, request: Request) -> Response:
        # Trigger generation of a new recommendation on-demand
        model = request.data.get("model", "llama3")
        recommendation = AITutorService.get_learning_recommendations(
            user=request.user,
            model=model
        )
        serializer = AILearningRecommendationResponseSerializer(recommendation)
        return Response({
            "success": True,
            "data": serializer.data
        }, status=status.HTTP_201_CREATED)


class AIConversationHistoryView(APIView, LimitOffsetPagination):
    """Returns a paginated list of conversation sessions or message logs for a session."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request: Request) -> Response:
        conversation_id = request.query_params.get("conversation_id")
        
        if conversation_id:
            # Retrieve messages for specific conversation session
            try:
                conversation = AIConversation.objects.get(id=conversation_id, user=request.user)
            except (AIConversation.DoesNotExist, ValidationError):
                return Response({
                    "success": False,
                    "error": {
                        "code": "ERR_NOT_FOUND",
                        "message": "Conversation session not found."
                    }
                }, status=status.HTTP_404_NOT_FOUND)
            
            messages = AIMessage.objects.filter(conversation=conversation).order_by("created_at")
            results = self.paginate_queryset(messages, request, view=self)
            serializer = AIMessageSerializer(results, many=True)
            return self.get_paginated_response(serializer.data)
            
        else:
            # List all conversations
            conversations = AIConversation.objects.filter(user=request.user).order_by("-last_message_at")
            results = self.paginate_queryset(conversations, request, view=self)
            serializer = AIConversationResponseSerializer(results, many=True)
            return self.get_paginated_response(serializer.data)

    def get_paginated_response(self, data: Any) -> Response:
        return Response({
            "success": True,
            "data": {
                "count": self.count,
                "next": self.get_next_link(),
                "previous": self.get_previous_link(),
                "results": data
            }
        })

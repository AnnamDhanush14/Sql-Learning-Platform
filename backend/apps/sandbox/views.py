from rest_framework import status
from rest_framework.views import APIView
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from apps.sandbox.services import SandboxService
from apps.sandbox.models import QuerySubmission, QueryExecution
from apps.sandbox.serializers import (
    SQLQueryRequestSerializer,
    SubmitSolutionRequestSerializer,
    QuerySubmissionSerializer,
    QueryExecutionSerializer
)


class ExecuteQueryView(APIView):
    """Securely executes a SELECT query inside a read-only transactional cursor with a timeout."""
    permission_classes = [IsAuthenticated]

    def post(self, request: Request) -> Response:
        serializer = SQLQueryRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "ERR_VALIDATION_FAILED",
                        "message": "Input validation failed.",
                        "details": serializer.errors
                    }
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        sql_query = serializer.validated_data["sql_query"]
        try:
            cols, rows, error, execution = SandboxService.execute_query(
                user=request.user,
                sql_query=sql_query,
                context="execute"
            )
            
            # Map database tuple output list to JSON-serializable list of row dictionaries
            rows_serialized = [dict(zip(cols, row)) for row in rows]

            return Response({
                "success": True,
                "data": {
                    "columns": cols,
                    "rows": rows_serialized,
                    "row_count": len(rows),
                    "execution_time_ms": execution.execution_time_ms,
                    "was_blocked": execution.was_blocked,
                    "block_reason": execution.block_reason,
                    "error_message": error
                }
            })
        except Exception as e:
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "ERR_INTERNAL_ERROR",
                        "message": str(e)
                    }
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class ValidateQueryView(APIView):
    """Performs security and structural checks against SQL injection write patterns without running it."""
    permission_classes = [IsAuthenticated]

    def post(self, request: Request) -> Response:
        serializer = SQLQueryRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "ERR_VALIDATION_FAILED",
                        "message": "Input validation failed.",
                        "details": serializer.errors
                    }
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        sql_query = serializer.validated_data["sql_query"]
        try:
            is_valid, errors = SandboxService.validate_sql(request.user, sql_query)
            return Response({
                "success": True,
                "data": {
                    "is_valid": is_valid,
                    "errors": errors
                }
            })
        except Exception as e:
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "ERR_INTERNAL_ERROR",
                        "message": str(e)
                    }
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class SubmitSolutionView(APIView):
    """Grades and processes user query submissions, issuing gamification points on correct answers."""
    permission_classes = [IsAuthenticated]

    def post(self, request: Request) -> Response:
        serializer = SubmitSolutionRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "ERR_VALIDATION_FAILED",
                        "message": "Input validation failed.",
                        "details": serializer.errors
                    }
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        validated_data = serializer.validated_data
        try:
            submission = SandboxService.submit_solution(
                user=request.user,
                level_id=validated_data["level_id"],
                sql_query=validated_data["sql_query"],
                solve_time_seconds=validated_data.get("solve_time_seconds"),
                is_daily_challenge=validated_data.get("is_daily_challenge", False)
            )
            response_serializer = QuerySubmissionSerializer(submission)
            return Response({
                "success": True,
                "data": response_serializer.data
            })
        except ValueError as e:
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "ERR_LEVEL_NOT_FOUND",
                        "message": str(e)
                    }
                },
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "ERR_INTERNAL_ERROR",
                        "message": str(e)
                    }
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class SubmissionHistoryView(APIView):
    """Retrieves list of past solution submissions for the authenticated user."""
    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        try:
            submissions = QuerySubmission.objects.filter(user=request.user).order_by("-submitted_at")
            serializer = QuerySubmissionSerializer(submissions, many=True)
            return Response({
                "success": True,
                "data": serializer.data
            })
        except Exception as e:
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "ERR_INTERNAL_ERROR",
                        "message": str(e)
                    }
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class ExecutionHistoryView(APIView):
    """Retrieves list of past raw query execution logs for the authenticated user."""
    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        try:
            executions = QueryExecution.objects.filter(user=request.user).order_by("-executed_at")
            serializer = QueryExecutionSerializer(executions, many=True)
            return Response({
                "success": True,
                "data": serializer.data
            })
        except Exception as e:
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "ERR_INTERNAL_ERROR",
                        "message": str(e)
                    }
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

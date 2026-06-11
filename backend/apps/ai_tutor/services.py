import json
import logging
import re
import time
import uuid
from typing import Dict, Any, List, Tuple, Optional

import requests
from django.conf import settings
from django.db import transaction
from django.utils import timezone
from django.contrib.auth import get_user_model

from apps.levels.models import Level, LevelHint, ExpectedOutput
from apps.sandbox.models import QuerySubmission
from apps.progress.models import UserProgress
from apps.progress.services import ProgressService
from apps.gamification.services import GamificationService
from apps.gamification.models import XPTransactionType, CoinTransactionType
from apps.ai_tutor.models import AIConversation, AIMessage, HintRequest, QueryAnalysis, LearningRecommendation
from apps.ai_tutor.prompts import TutorPrompts

logger = logging.getLogger(__name__)
User = get_user_model()


class MockOllama:
    """Mock client producing canned Socratic and structured JSON responses for offline/test environments."""

    @classmethod
    def get_canned_response(cls, model: str, system_prompt: str, prompt: str) -> Tuple[str, int]:
        """Analyzes prompts and returns realistic socratic and JSON strings to match tutor expectations."""
        # Calculate mock token count
        tokens = len(system_prompt + prompt) // 4 + 50

        # Case 1: Learning recommendations (requires JSON output)
        if "recommendation" in prompt.lower() or "recommendations" in prompt.lower():
            # Extract mistakes if any to make it feel dynamic
            concept_name = "Aggregations"
            reasoning = "Based on your recent mistakes, you seem to struggle with grouping rows. We recommend reinforcing GROUP BY and SUM/COUNT functions."
            if "join" in prompt.lower():
                concept_name = "JOIN statements"
                reasoning = "You had errors on join keys. We suggest reinforcing INNER JOIN and LEFT JOIN matching conditions."
            
            response_json = {
                "concept_name": concept_name,
                "difficulty": "intermediate",
                "reasoning": reasoning
            }
            return json.dumps(response_json), tokens

        # Case 2: Hint generation
        if "requested hint tier" in prompt.lower():
            if "tier 1" in prompt.lower():
                return (
                    "Directional Hint: Look at the table structure for the target table. "
                    "You need to retrieve records using the SELECT keyword. Can you identify the columns "
                    "mentioned in the scenario description?",
                    tokens
                )
            elif "tier 2" in prompt.lower():
                return (
                    "Conceptual Hint: The question asks you to filter records. "
                    "In SQL, filtering is done using the WHERE clause. Which column should you check "
                    "to filter for the specific condition?",
                    tokens
                )
            else:  # Tier 3
                return (
                    "Near Answer Hint: The structure of your query should look like: "
                    "SELECT columns FROM table WHERE condition = 'value'. Remember to end the query "
                    "with a semicolon. What would the query look like for your specific columns?",
                    tokens
                )

        # Case 3: Query Analysis
        if "incorrect sql query submission" in prompt.lower():
            # Extract user's submitted SQL from prompt
            sql_match = re.search(r"User's Submitted SQL:\s*(.*)", prompt)
            user_sql = sql_match.group(1) if sql_match else "SELECT *"
            
            explanation = (
                f"I noticed that your query: `{user_sql}` retrieves all records or columns from the table. "
                f"However, the objective asks for a filtered set of columns and rows."
            )
            guiding_question = "Which SQL clause is used to narrow down columns, and which clause filters the rows?"
            
            # Combine for single-string output if requested
            return f"{explanation}\n\nGuiding Question: {guiding_question}", tokens

        # Case 4: Socratic Chat
        # Check if user query matches common concepts
        guiding_question = "What happens if you use a WHERE clause to filter columns instead of rows?"
        reply = "In SQL, column selection is handled in the SELECT clause, whereas row filtering belongs to the WHERE clause."
        
        if "join" in prompt.lower():
            reply = "A JOIN operation combines rows from two or more tables based on a related column between them."
            guiding_question = "What is the key difference between an INNER JOIN and a LEFT JOIN in terms of matched rows?"
        elif "group by" in prompt.lower() or "aggregate" in prompt.lower():
            reply = "The GROUP BY clause groups rows that have the same values into summary rows, typically used with aggregate functions like COUNT, MAX, MIN, SUM, or AVG."
            guiding_question = "Why must any non-aggregated column in the SELECT list be included in the GROUP BY clause?"
        
        # Ensure it conforms to Socratic rules (concept explanation + one guiding question)
        return f"{reply}\n\n{guiding_question}", tokens


class AITutorService:
    """Service layer managing Socratic tutor sessions, progressive hints, query analyses, and model invocations."""

    # Map generic names to local Ollama defaults
    MODEL_MAPPING = {
        "llama3": "llama3:8b",
        "mistral": "mistral:7b",
        "deepseek-r1": "deepseek-r1:8b",
        "llama3:8b": "llama3:8b",
        "mistral:7b": "mistral:7b",
        "deepseek-r1:8b": "deepseek-r1:8b",
        "deepseek-r1 distill": "deepseek-r1:8b",
    }

    @classmethod
    def get_ollama_model_name(cls, model_param: str) -> str:
        """Resolves the user selected model string to a verified Ollama slug."""
        model_key = (model_param or "").lower().strip()
        return cls.MODEL_MAPPING.get(model_key, getattr(settings, "OLLAMA_MODEL", "llama3:8b"))

    @classmethod
    def call_ollama(cls, model: str, system_prompt: str, prompt: str) -> Tuple[str, int]:
        """Makes an HTTP request to the local Ollama REST server, falling back to MockOllama if offline/testing."""
        is_testing = getattr(settings, "TESTING", False)
        
        if is_testing:
            return MockOllama.get_canned_response(model, system_prompt, prompt)

        host = getattr(settings, "OLLAMA_HOST", "http://localhost:11434")
        url = f"{host}/api/generate"
        payload = {
            "model": model,
            "prompt": prompt,
            "system": system_prompt,
            "stream": False,
            "options": {
                "temperature": 0.3
            }
        }
        
        try:
            response = requests.post(url, json=payload, timeout=8.0)
            if response.status_code == 200:
                data = response.json()
                response_text = data.get("response", "")
                # Estimate tokens or read from Ollama prompt_eval_count + eval_count if available
                prompt_tokens = data.get("prompt_eval_count", len(prompt) // 4)
                eval_tokens = data.get("eval_count", len(response_text) // 4)
                total_tokens = prompt_tokens + eval_tokens
                return response_text, total_tokens
            else:
                logger.warning(f"Ollama server returned status code {response.status_code}. Using MockOllama fallback.")
        except requests.RequestException as e:
            logger.warning(f"Failed to connect to Ollama server at {url}: {e}. Using MockOllama fallback.")

        return MockOllama.get_canned_response(model, system_prompt, prompt)

    @classmethod
    def get_or_create_conversation(cls, user: User, level_id: int, model: str = "llama3") -> AIConversation:
        """Gets or creates an active conversation session for a user on a given level."""
        try:
            level = Level.objects.get(id=level_id, is_published=True)
        except Level.DoesNotExist:
            raise ValueError("Level not found or not published.")

        # Assert level is unlocked
        if not ProgressService.is_level_unlocked(user, level):
            raise PermissionError("Level is currently locked for the user.")

        resolved_model = cls.get_ollama_model_name(model)
        
        # Get active conversation
        conversation = AIConversation.objects.filter(
            user=user,
            level=level,
            is_active=True
        ).first()

        if not conversation:
            # Create a new session
            backend_type = getattr(settings, "AI_BACKEND", "ollama")
            conversation = AIConversation.objects.create(
                user=user,
                level=level,
                model_used=resolved_model,
                backend_used=backend_type,
                is_active=True
            )
            # Seed the initial greeting message
            AIMessage.objects.create(
                conversation=conversation,
                user=user,
                role=AIMessage.Role.SYSTEM,
                content=TutorPrompts.SOCRATIC_SYSTEM_PROMPT
            )
            # Generate assistant greeting
            greeting_text = (
                f"Hi! I am your Socratic SQL Tutor. I am here to help you solve the level: '{level.title}'. "
                f"The objective is to: {level.learning_objective}. How can I assist you?"
            )
            AIMessage.objects.create(
                conversation=conversation,
                user=user,
                role=AIMessage.Role.ASSISTANT,
                content=greeting_text
            )
            conversation.message_count = 2
            conversation.save()

        return conversation

    @classmethod
    @transaction.atomic
    def generate_chat_response(cls, conversation_id: str, message: str, model_override: Optional[str] = None) -> AIMessage:
        """Appends user message to session, triggers Socratic prompt evaluation, and logs response."""
        start_time = time.time()
        try:
            conversation = AIConversation.objects.select_for_update().get(id=conversation_id, is_active=True)
        except AIConversation.DoesNotExist:
            raise ValueError("Active conversation session not found.")

        user = conversation.user
        level = conversation.level

        # 1. Save user message
        user_msg = AIMessage.objects.create(
            conversation=conversation,
            user=user,
            role=AIMessage.Role.USER,
            content=message
        )

        # 2. Build history payload
        past_msgs = AIMessage.objects.filter(conversation=conversation).order_by("created_at")
        history_list = []
        for msg in past_msgs:
            if msg.role != AIMessage.Role.SYSTEM:
                history_list.append({
                    "role": msg.role,
                    "content": msg.content
                })

        # 3. Retrieve context sources
        progress = ProgressService.get_or_create_progress(user)
        schemas = level.schemas.all()
        schema_info = []
        for s in schemas:
            schema_info.append({
                "table_name": s.table_name,
                "columns": s.column_definitions,
                "description": s.description
            })

        level_info = {
            "title": level.title,
            "difficulty": level.difficulty,
            "question_text": level.question_text,
            "dataset_theme": level.dataset_theme,
            "schemas": json.dumps(schema_info)
        }

        progress_info = {
            "completion_percentage": float(progress.completion_percentage),
            "correct_attempts": progress.correct_attempts,
            "total_attempts": progress.total_attempts
        }

        # 4. Formulate Socratic prompt
        prompt = TutorPrompts.build_chat_prompt(
            level_info=level_info,
            user_progress=progress_info,
            history=history_list,
            user_message=message
        )

        # 5. Call AI
        resolved_model = cls.get_ollama_model_name(model_override or conversation.model_used)
        ai_reply, tokens = cls.call_ollama(
            model=resolved_model,
            system_prompt=TutorPrompts.SOCRATIC_SYSTEM_PROMPT,
            prompt=prompt
        )

        # 6. Save assistant reply
        response_time = int((time.time() - start_time) * 1000)
        assistant_msg = AIMessage.objects.create(
            conversation=conversation,
            user=user,
            role=AIMessage.Role.ASSISTANT,
            content=ai_reply,
            tokens_used=tokens,
            response_time_ms=response_time
        )

        # Update conversation meta
        conversation.message_count = AIMessage.objects.filter(conversation=conversation).count()
        conversation.tokens_used += tokens
        conversation.last_message_at = timezone.now()
        if model_override:
            conversation.model_used = resolved_model
        conversation.save()

        return assistant_msg

    @classmethod
    @transaction.atomic
    def generate_hint(
        cls, user: User, level_id: int, tier: int, unlock_method: str = "free", model: str = "llama3"
    ) -> HintRequest:
        """Deducts coins or penalties XP, generates progressive hints, and logs hint reveal snapshots."""
        try:
            level = Level.objects.get(id=level_id, is_published=True)
        except Level.DoesNotExist:
            raise ValueError("Level not found or not published.")

        if tier not in [1, 2, 3]:
            raise ValueError("Hint tier must be 1, 2, or 3.")

        # Check if hint already unlocked in database
        existing_req = HintRequest.objects.filter(
            user=user,
            level=level,
            tier_revealed=tier
        ).first()
        if existing_req:
            return existing_req

        # Resolve penalties depending on unlock method
        coins_spent = 0
        xp_penalized = 0

        if unlock_method == HintRequest.UnlockMethod.COIN_PURCHASE:
            # Determine coin cost for the hint tier
            coins_spent = 15 if tier == 1 else (25 if tier == 2 else 40)
            # Deduct coins from user wallet
            GamificationService.deduct_coins(
                user=user,
                amount=coins_spent,
                transaction_type=CoinTransactionType.SPEND_HINT,
                description=f"Unlocked Hint Tier {tier} on Level {level_id}"
            )
        elif unlock_method == HintRequest.UnlockMethod.FREE:
            # XP penalty applies if free unlock
            xp_penalized = level.xp_hint_penalty_1 if tier == 1 else (level.xp_hint_penalty_2 if tier == 2 else level.xp_hint_penalty_3)
            if xp_penalized > 0:
                GamificationService.award_xp(
                    user=user,
                    amount=-xp_penalized,
                    transaction_type=XPTransactionType.HINT_PENALTY,
                    description=f"XP penalty for Free Hint Tier {tier} on Level {level_id}"
                )

        # Retrieve level canonical hint or generate via AI
        level_hint = LevelHint.objects.filter(level=level, tier=tier).first()
        
        if level_hint:
            hint_text = level_hint.hint_text
            # Increment reveal stats
            level_hint.reveal_count += 1
            level_hint.save()
        else:
            # Generate hint using AI
            previous_hints = list(
                HintRequest.objects.filter(user=user, level=level).values_list("hint_text_at_reveal", flat=True)
            )
            
            canonical_solution = ""
            try:
                if hasattr(level, "expected_output"):
                    canonical_solution = level.expected_output.reference_solution
            except ExpectedOutput.DoesNotExist:
                pass

            level_info = {
                "title": level.title,
                "question_text": level.question_text,
                "reference_solution": canonical_solution
            }

            prompt = TutorPrompts.build_hint_prompt(
                level_info=level_info,
                tier=tier,
                previous_hints=previous_hints
            )

            resolved_model = cls.get_ollama_model_name(model)
            generated_text, _ = cls.call_ollama(
                model=resolved_model,
                system_prompt=TutorPrompts.SOCRATIC_SYSTEM_PROMPT,
                prompt=prompt
            )

            # Save generated hint as official catalog level hint
            level_hint = LevelHint.objects.create(
                level=level,
                tier=tier,
                hint_text=generated_text,
                is_ai_generated=True,
                xp_penalty=xp_penalized,
                coin_cost=coins_spent,
                reveal_count=1
            )
            hint_text = generated_text

        # Create HintRequest Log
        hint_req = HintRequest.objects.create(
            user=user,
            level=level,
            hint=level_hint,
            tier_revealed=tier,
            unlock_method=unlock_method,
            coins_spent=coins_spent,
            xp_penalized=xp_penalized,
            hint_text_at_reveal=hint_text
        )

        # Track usage in UserProgress
        progress = ProgressService.get_or_create_progress(user)
        progress.hints_used_count += 1
        progress.save()

        # Update LevelStatus hints_revealed if progress app supports it
        # Try updating user level status hints revealed if applicable
        # This keeps the user progress level status in sync
        try:
            from apps.progress.models import LevelStatus
            lvl_status, _ = LevelStatus.objects.get_or_create(user=user, level=level)
            if tier not in lvl_status.hints_revealed:
                lvl_status.hints_revealed.append(tier)
                lvl_status.save()
        except ImportError:
            pass

        return hint_req

    @classmethod
    @transaction.atomic
    def analyze_query(cls, user: User, submission_id: str, conversation_id: Optional[str] = None, model: str = "llama3") -> QueryAnalysis:
        """Runs conceptual Socratic mistake analysis on an incorrect query submission."""
        start_time = time.time()
        try:
            submission = QuerySubmission.objects.get(id=submission_id, user=user)
        except QuerySubmission.DoesNotExist:
            raise ValueError("Query submission not found.")

        # Ensure submission was incorrect
        if submission.is_correct:
            raise ValueError("Cannot analyze a correct query submission.")

        # Retrieve level details
        level = submission.level
        canonical_solution = ""
        expected_columns = []
        expected_row_count = 0

        try:
            if hasattr(level, "expected_output"):
                canonical_solution = level.expected_output.reference_solution
                expected_columns = level.expected_output.expected_columns
                expected_row_count = level.expected_output.row_count
        except ExpectedOutput.DoesNotExist:
            pass

        level_info = {
            "title": level.title,
            "question_text": level.question_text,
            "reference_solution": canonical_solution
        }

        expected_output = {
            "expected_columns": expected_columns,
            "row_count": expected_row_count
        }

        # Build analysis prompt
        prompt = TutorPrompts.build_query_analysis_prompt(
            level_info=level_info,
            user_sql=submission.sql_query,
            error_message=submission.error_message,
            expected_output=expected_output
        )

        resolved_model = cls.get_ollama_model_name(model)
        ai_reply, tokens = cls.call_ollama(
            model=resolved_model,
            system_prompt=TutorPrompts.SOCRATIC_SYSTEM_PROMPT,
            prompt=prompt
        )

        # Parse AI reply to extract explanation vs guiding question
        # Split by typical markers: "Guiding Question:" or similar
        explanation = ai_reply
        guiding_question = ""
        
        split_markers = ["guiding question:", "question:", "\n\n"]
        for marker in split_markers:
            if marker in ai_reply.lower():
                parts = re.split(rf"(?i){re.escape(marker)}", ai_reply, maxsplit=1)
                if len(parts) == 2:
                    explanation = parts[0].strip()
                    guiding_question = parts[1].strip()
                    break

        if not guiding_question:
            # Check if there is a sentence ending with a question mark at the end
            sentences = re.split(r'(?<=[.!?])\s+', ai_reply)
            if sentences and sentences[-1].endswith('?'):
                guiding_question = sentences[-1]
                explanation = " ".join(sentences[:-1]).strip()

        # Retrieve conversation session if provided
        conv = None
        if conversation_id:
            try:
                conv = AIConversation.objects.get(id=conversation_id, user=user)
            except AIConversation.DoesNotExist:
                pass

        # Save query analysis
        response_time = int((time.time() - start_time) * 1000)
        analysis = QueryAnalysis.objects.create(
            user=user,
            submission=submission,
            conversation=conv,
            analyzed_sql=submission.sql_query,
            error_message=submission.error_message,
            ai_explanation=explanation,
            ai_guiding_question=guiding_question,
            model_used=resolved_model,
            response_time_ms=response_time,
            tokens_used=tokens
        )

        return analysis

    @classmethod
    @transaction.atomic
    def get_learning_recommendations(cls, user: User, model: str = "llama3") -> LearningRecommendation:
        """Analyzes user performance rate and incorrect queries logs to recommend curriculum concepts updates."""
        progress = ProgressService.get_or_create_progress(user)
        
        # Calculate accuracy rate from user progress details
        accuracy_rate = 0.0
        if progress.total_attempts > 0:
            accuracy_rate = round((progress.correct_attempts / progress.total_attempts) * 100, 2)

        # Retrieve recent 5 incorrect submissions SQL
        recent_mistakes = list(
            QuerySubmission.objects.filter(
                user=user,
                is_correct=False
            ).order_by("-submitted_at")[:5].values_list("sql_query", flat=True)
        )

        progress_info = {
            "completion_percentage": float(progress.completion_percentage),
            "accuracy_rate": accuracy_rate
        }

        # Build recommendation prompt
        prompt = TutorPrompts.build_recommendation_prompt(
            user_progress=progress_info,
            recent_mistakes=recent_mistakes
        )

        resolved_model = cls.get_ollama_model_name(model)
        ai_reply, _ = cls.call_ollama(
            model=resolved_model,
            system_prompt="You are a helpful JSON parser. You must strictly output valid JSON content only.",
            prompt=prompt
        )

        # Parse json
        concept_name = "Aggregations"
        difficulty = "intermediate"
        reasoning = "Reinforce GROUP BY statements and aggregate functions based on your incorrect sandbox query executions."

        try:
            # Clean possible deepseek thinking tokens or markdown formatting blocks
            clean_reply = ai_reply
            if "<think>" in clean_reply:
                clean_reply = re.sub(r"<think>.*?</think>", "", clean_reply, flags=re.DOTALL)
            if "```json" in clean_reply:
                clean_reply = re.search(r"```json\s*(.*?)\s*```", clean_reply, re.DOTALL).group(1)
            elif "```" in clean_reply:
                clean_reply = re.search(r"```\s*(.*?)\s*```", clean_reply, re.DOTALL).group(1)
            
            clean_reply = clean_reply.strip()
            data = json.loads(clean_reply)
            concept_name = data.get("concept_name", concept_name)
            difficulty = data.get("difficulty", difficulty)
            reasoning = data.get("reasoning", reasoning)
        except Exception as e:
            logger.warning(f"Failed to parse AI recommendation JSON: {e}. Output text: {ai_reply}")
            # Fall back parsing using simple string searching if structured parsing fails
            if "join" in ai_reply.lower():
                concept_name = "JOIN statements"
                reasoning = "Reinforce JOIN matching clauses and keys based on recent errors."
            elif "subquer" in ai_reply.lower():
                concept_name = "Subqueries"
                reasoning = "Reinforce nested queries syntax based on recent errors."

        # Create recommendation entry
        recommendation = LearningRecommendation.objects.create(
            user=user,
            concept_name=concept_name,
            difficulty=difficulty,
            reasoning=reasoning,
            is_completed=False
        )

        return recommendation

class TutorPrompts:
    """Stores structured system prompts and templates for Socratic SQL tutoring."""

    SOCRATIC_SYSTEM_PROMPT = (
        "You are an expert Socratic SQL Tutor on an interactive SQL learning platform.\n"
        "Your mission is to guide the user to solve their SQL task using Socratic questioning.\n\n"
        "Rules:\n"
        "1. NEVER give the user the final SQL solution query under any circumstances.\n"
        "2. Break down concepts step-by-step. Explain database schemas, JOIN types, and aggregate functions.\n"
        "3. Explain syntax or logical mistakes conceptually. Encourage the user to spot where their logic deviates.\n"
        "4. Ask exactly ONE guiding question in each response to prompt the user to think.\n"
        "5. Tailor your language to the user's difficulty level (e.g. beginner/intermediate/advanced)."
    )

    @classmethod
    def build_chat_prompt(cls, level_info: dict, user_progress: dict, history: list, user_message: str) -> str:
        """Constructs the full context prompt for chat tutoring sessions."""
        history_str = "\n".join([f"{msg['role']}: {msg['content']}" for msg in history[-10:]])
        
        prompt = (
            f"--- Level Context ---\n"
            f"Level Title: {level_info.get('title')}\n"
            f"Difficulty: {level_info.get('difficulty')}\n"
            f"Question: {level_info.get('question_text')}\n"
            f"Dataset Theme: {level_info.get('dataset_theme')}\n"
            f"Schemas: {level_info.get('schemas')}\n\n"
            f"--- User Progress ---\n"
            f"Completions Percentage: {user_progress.get('completion_percentage')}%\n"
            f"Correct Attempts: {user_progress.get('correct_attempts')}/{user_progress.get('total_attempts')}\n\n"
            f"--- Conversation History ---\n"
            f"{history_str}\n\n"
            f"User: {user_message}\n"
            f"Tutor:"
        )
        return prompt

    @classmethod
    def build_hint_prompt(cls, level_info: dict, tier: int, previous_hints: list) -> str:
        """Formulates the prompt to generate a tiered, progressive hint (1=Direction, 2=Concept, 3=Near Answer)."""
        tier_names = {
            1: "Tier 1 (Directional) - Guide the user on where to start (e.g., table name, column selection, or basic SELECT). Do not explain logic in depth.",
            2: "Tier 2 (Conceptual) - Explain the SQL concept needed (e.g., WHERE filtering, GROUP BY, or JOIN keys).",
            3: "Tier 3 (Near Solution) - Provide a detailed pseudocode or close syntactic outline of the query structure, but do not write the exact SQL query."
        }
        
        prompt = (
            f"Generate a progressive SQL hint for the following level:\n"
            f"Level Title: {level_info.get('title')}\n"
            f"Question: {level_info.get('question_text')}\n"
            f"Canonical Solution: {level_info.get('reference_solution')}\n\n"
            f"Requested Hint Tier: {tier_names.get(tier)}\n"
            f"Previous Hints Given: {previous_hints}\n\n"
            f"Output only the hint text directly, keeping it short, encouraging, and Socratic."
        )
        return prompt

    @classmethod
    def build_query_analysis_prompt(cls, level_info: dict, user_sql: str, error_message: str, expected_output: dict) -> str:
        """Constructs the context prompt to analyze a wrong or broken query submission."""
        prompt = (
            f"Analyze the following incorrect SQL query submission:\n\n"
            f"Level Title: {level_info.get('title')}\n"
            f"Question: {level_info.get('question_text')}\n"
            f"Canonical Solution: {level_info.get('reference_solution')}\n"
            f"User's Submitted SQL: {user_sql}\n"
            f"Database Error Message (if any): {error_message or 'No syntax errors, but results did not match expected output.'}\n"
            f"Expected Output Columns: {expected_output.get('expected_columns')}\n"
            f"Expected Row Count: {expected_output.get('row_count')}\n\n"
            f"Explain the user's mistake conceptually. Do not give them the corrected SQL query. "
            f"Ask a guiding question at the end to help them fix their query."
        )
        return prompt

    @classmethod
    def build_recommendation_prompt(cls, user_progress: dict, recent_mistakes: list) -> str:
        """Formulates the prompt to generate concept reinforcement recommendations."""
        prompt = (
            f"Analyze the user's progress and recent mistakes to generate learning recommendations:\n\n"
            f"User Completion Rate: {user_progress.get('completion_percentage')}%\n"
            f"Accuracy Rate: {user_progress.get('accuracy_rate')}%\n"
            f"Recent Mistake Queries: {recent_mistakes}\n\n"
            f"Recommend exactly one SQL concept (e.g., 'Aggregations', 'Subqueries', 'JOIN statements') "
            f"that they should reinforce, why they need to reinforce it based on their mistakes, and "
            f"provide a recommended topic. Output format must be JSON: "
            f"{{\"concept_name\": \"...\", \"difficulty\": \"...\", \"reasoning\": \"...\"}}"
        )
        return prompt

import time
from typing import List, Tuple, Dict, Any, Optional
from django.db import transaction, connections
from django.utils import timezone
from django.contrib.auth import get_user_model

from apps.levels.models import Level, ExpectedOutput, AcceptedSolution
from apps.progress.models import HintUsage
from apps.progress.services import ProgressService
from apps.gamification.services import GamificationService
from apps.gamification.models import XPTransactionType, CoinTransactionType
from apps.sandbox.models import QuerySubmission, QueryExecution, ValidationResult, SandboxDataset
from apps.sandbox.validators import SQLValidator

User = get_user_model()


class SandboxService:
    """Manages secure SQL query execution, safety validation, result matching, and solution submission grading."""

    @classmethod
    def validate_sql(cls, user: User, sql_query: str) -> Tuple[bool, List[str]]:
        """Validates query against SQL injections and write commands blacklist."""
        errors = SQLValidator.validate_query(sql_query)
        return len(errors) == 0, errors

    @classmethod
    def execute_readonly_query(cls, sql: str) -> Tuple[List[str], List[Tuple], Optional[str]]:
        """Executes a user query safely in a read-only rolled-back PostgreSQL transaction with a statement timeout."""
        # Use sandbox database connection alias if configured; fallback to default
        db_alias = "sandbox" if "sandbox" in connections else "default"
        conn = connections[db_alias]

        columns: List[str] = []
        rows: List[Tuple] = []
        error: Optional[str] = None

        try:
            with transaction.atomic(using=db_alias):
                with conn.cursor() as cursor:
                    # Enforce PostgreSQL execution timeout (5000ms = 5 seconds)
                    try:
                        cursor.execute("SET LOCAL statement_timeout = 5000;")
                    except Exception:
                        # SQLite (in tests) or other databases do not support statement_timeout; pass silently
                        pass

                    cursor.execute(sql)

                    if cursor.description:
                        columns = [desc[0] for desc in cursor.description]
                        # Row limit protection - fetch at most 100 rows
                        rows = cursor.fetchmany(100)

                # Force rollback of the atomic transaction to prevent any side effects or database mutations
                transaction.set_rollback(True, using=db_alias)
        except Exception as e:
            error = str(e)

        return columns, rows, error

    @classmethod
    @transaction.atomic
    def execute_query(
        cls, user: User, sql_query: str, context: str = "execute", submission: Optional[QuerySubmission] = None
    ) -> Tuple[List[str], List[Tuple], Optional[str], QueryExecution]:
        """Safely executes query, logging validation states and database performance outcomes."""
        start_time = time.time()
        
        # 1. Run security validations
        is_valid, errors = cls.validate_sql(user, sql_query)
        
        execution = QueryExecution(
            user=user,
            submission=submission,
            sql_query=sql_query,
            execution_context=context,
            was_blocked=not is_valid,
            block_reason=errors[0] if errors else None
        )

        columns: List[str] = []
        rows: List[Tuple] = []
        error_msg: Optional[str] = None

        if is_valid:
            # 2. Run read-only execution
            columns, rows, error_msg = cls.execute_readonly_query(sql_query)
            execution.is_success = error_msg is None
            execution.error_message = error_msg
            execution.rows_returned = len(rows)
        else:
            execution.is_success = False
            execution.error_message = f"Validation blocked: {', '.join(errors)}"
            error_msg = execution.error_message

        end_time = time.time()
        execution.execution_time_ms = int((end_time - start_time) * 1000)
        execution.save()

        # Save validation detail logs
        ValidationResult.objects.create(
            query_execution=execution,
            is_valid=is_valid,
            errors=errors
        )

        return columns, rows, error_msg, execution

    @classmethod
    def compare_results(cls, actual_cols: List[str], actual_rows: List[Tuple], expected: ExpectedOutput) -> bool:
        """Evaluates actual outputs against expected catalog configurations, matching strategy, and columns order constraints."""
        actual_cols_lower = [c.lower() for c in actual_cols]
        expected_cols_lower = [c.lower() for c in expected.expected_columns]

        # 1. Validate Columns Match
        if expected.column_order_matters:
            if actual_cols_lower != expected_cols_lower:
                return False
        else:
            if set(actual_cols_lower) != set(expected_cols_lower):
                return False

        # 2. Normalize and map actual rows
        actual_dicts = []
        for row in actual_rows:
            row_dict = {}
            for col, val in zip(actual_cols_lower, row):
                # Standardize Decimal values for comparative floats matching
                if hasattr(val, "to_eng_string") or hasattr(val, "normalize"):
                    row_dict[col] = float(val)
                else:
                    row_dict[col] = val
            actual_dicts.append(row_dict)

        # Normalize expected rows
        expected_dicts = []
        for row in expected.expected_rows:
            row_dict = {}
            for col, val in row.items():
                row_dict[col.lower()] = val
            expected_dicts.append(row_dict)

        # 3. Apply comparison strategy checks
        if expected.match_strategy == "exact":
            if len(actual_dicts) != len(expected_dicts):
                return False
            for act, exp in zip(actual_dicts, expected_dicts):
                if not cls._row_match(act, exp):
                    return False
            return True

        elif expected.match_strategy == "order_insensitive":
            if len(actual_dicts) != len(expected_dicts):
                return False
            
            remaining_act = list(actual_dicts)
            for exp in expected_dicts:
                matched = None
                for act in remaining_act:
                    if cls._row_match(act, exp):
                        matched = act
                        break
                if matched is not None:
                    remaining_act.remove(matched)
                else:
                    return False
            return True

        elif expected.match_strategy == "subset":
            for exp in expected_dicts:
                matched = False
                for act in actual_dicts:
                    if cls._row_match(act, exp):
                        matched = True
                        break
                if not matched:
                    return False
            return True

        elif expected.match_strategy == "count_only":
            return len(actual_dicts) == expected.row_count

        return False

    @classmethod
    def _row_match(cls, row_act: Dict[str, Any], row_exp: Dict[str, Any]) -> bool:
        """Determines if keys and values match between actual and expected row mappings."""
        for key in row_exp:
            if key not in row_act:
                return False
            val_act = row_act[key]
            val_exp = row_exp[key]
            
            # Numeric tolerance comparisons
            if isinstance(val_act, (int, float)) and isinstance(val_exp, (int, float)):
                if abs(val_act - val_exp) > 1e-6:
                    return False
            else:
                if str(val_act) != str(val_exp):
                    return False
        return True

    @classmethod
    @transaction.atomic
    def submit_solution(
        cls, user: User, level_id: int, sql_query: str, solve_time_seconds: Optional[int] = None, is_daily_challenge: bool = False
    ) -> QuerySubmission:
        """Logs and grades a level submission, updating streak progressions, achievements milestones, and leaderboards."""
        try:
            level = Level.objects.get(id=level_id, is_published=True)
            expected = ExpectedOutput.objects.get(level=level)
        except (Level.DoesNotExist, ExpectedOutput.DoesNotExist):
            raise ValueError("Level or Expected Output definition missing.")

        attempt_number = QuerySubmission.objects.filter(user=user, level=level).count() + 1

        submission = QuerySubmission(
            user=user,
            level=level,
            sql_query=sql_query,
            is_correct=False,
            is_daily_challenge=is_daily_challenge,
            attempt_number=attempt_number,
            time_to_solve_seconds=solve_time_seconds
        )

        # 1. Execute query safely
        cols, rows, error_msg, execution = cls.execute_query(user, sql_query, context="submit", submission=submission)
        
        submission.execution_time_ms = execution.execution_time_ms
        submission.result_row_count = len(rows) if cols else 0
        submission.error_message = error_msg

        if error_msg:
            submission.error_code = getattr(execution, "error_code", "ERR_SQL")
            submission.save()
            # Log incorrect attempt in Progress app
            ProgressService.track_level_attempt(user, level.id, sql_query, is_correct=False, execution_time_ms=execution.execution_time_ms or 0)
            return submission

        # 2. Check correctness (expected output or accepted alternative solutions)
        is_correct = cls.compare_results(cols, rows, expected)
        
        # Check against alternative solutions if canonical matching fails
        if not is_correct:
            alt_solutions = AcceptedSolution.objects.filter(level=level)
            for alt in alt_solutions:
                # String comparison normalization shortcut
                if sql_query.strip().lower() == alt.solution_sql.strip().lower():
                    is_correct = True
                    break
                # Or run it dynamically to compare outputs
                alt_cols, alt_rows, alt_err = cls.execute_readonly_query(alt.solution_sql)
                if not alt_err and alt_cols:
                    if len(cols) == len(alt_cols) and len(rows) == len(alt_rows):
                        # Construct a mock ExpectedOutput object for comparison matching
                        mock_expected = ExpectedOutput(
                            expected_columns=alt_cols,
                            expected_rows=[dict(zip(alt_cols, r)) for r in alt_rows],
                            row_count=len(alt_rows),
                            match_strategy=expected.match_strategy,
                            column_order_matters=expected.column_order_matters
                        )
                        if cls.compare_results(cols, rows, mock_expected):
                            is_correct = True
                            break

        submission.is_correct = is_correct
        submission.result_data = [dict(zip(cols, row)) for row in rows[:50]]  # Log first 50 rows in submission audit

        if is_correct:
            # 3. Calculate rewards
            xp_reward = level.xp_reward
            coins_reward = level.coin_reward
            
            first_try_bonus = level.xp_first_try_bonus if attempt_number == 1 else 0
            speed_bonus = level.xp_speed_bonus if (solve_time_seconds and level.time_limit_seconds and solve_time_seconds <= level.time_limit_seconds) else 0

            # Deduct hint penalties
            hints_used = list(HintUsage.objects.filter(user=user, level=level).values_list("tier_revealed", flat=True))
            hint_penalty = 0
            for tier in hints_used:
                if tier == 1:
                    hint_penalty += level.xp_hint_penalty_1
                elif tier == 2:
                    hint_penalty += level.xp_hint_penalty_2
                elif tier == 3:
                    hint_penalty += level.xp_hint_penalty_3

            xp_earned = max(xp_reward + first_try_bonus + speed_bonus - hint_penalty, 10)
            
            submission.xp_earned = xp_earned
            submission.coins_earned = coins_reward
            submission.xp_breakdown = {
                "base": xp_reward,
                "first_try_bonus": first_try_bonus,
                "speed_bonus": speed_bonus,
                "hint_penalty": -hint_penalty
            }
            submission.save()

            # 4. Award rewards
            GamificationService.award_xp(
                user=user,
                amount=xp_earned,
                transaction_type=XPTransactionType.LEVEL_COMPLETE,
                reference_id=submission.id,
                description=f"Solved Level {level.id}: {level.title}"
            )
            GamificationService.award_coins(
                user=user,
                amount=coins_reward,
                transaction_type=CoinTransactionType.LEVEL_COMPLETE,
                reference_id=submission.id,
                description=f"Solved Level {level.id}: {level.title}"
            )

            # Update streak
            GamificationService.update_streak(user)

            # Trigger Level Completion (which in turn triggers Achievements, Challenges, and Leaderboard updates automatically)
            ProgressService.track_level_completion(user, level.id, solve_time_seconds or 0, xp_earned, coins_reward)
        else:
            submission.save()
            # Log incorrect attempt
            ProgressService.track_level_attempt(user, level.id, sql_query, is_correct=False, execution_time_ms=execution.execution_time_ms or 0)

        return submission

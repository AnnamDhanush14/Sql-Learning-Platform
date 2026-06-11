import logging
from datetime import date, timedelta
from typing import Dict, Any, List, Optional, Tuple
from django.conf import settings
from django.db import transaction
from django.contrib.auth import get_user_model
from django.utils import timezone

import redis
from apps.leaderboards.models import LeaderboardType, UserRanking, LeaderboardSnapshot, RankingHistory

User = get_user_model()
logger = logging.getLogger(__name__)


class MockRedis:
    """Mock Redis client using Python dictionaries to facilitate local test suites execution."""
    
    def __init__(self):
        self.data: Dict[str, Dict[str, float]] = {}

    def zadd(self, key: str, mapping: Dict[str, float], **kwargs) -> int:
        if key not in self.data:
            self.data[key] = {}
        for member, score in mapping.items():
            self.data[key][member] = float(score)
        return len(mapping)

    def zincrby(self, key: str, amount: float, value: str) -> float:
        if key not in self.data:
            self.data[key] = {}
        current = self.data[key].get(value, 0.0)
        new_score = current + float(amount)
        self.data[key][value] = new_score
        return new_score

    def zrevrange(self, key: str, start: int, end: int, withscores: bool = False) -> List[Any]:
        if key not in self.data:
            return []
        sorted_items = sorted(self.data[key].items(), key=lambda x: x[1], reverse=True)
        sliced = sorted_items[start:end+1]
        if withscores:
            return [(member, score) for member, score in sliced]
        return [member for member, score in sliced]

    def zrevrank(self, key: str, member: str) -> Optional[int]:
        if key not in self.data or member not in self.data[key]:
            return None
        sorted_items = sorted(self.data[key].items(), key=lambda x: x[1], reverse=True)
        for rank, (m, _) in enumerate(sorted_items):
            if m == member:
                return rank
        return None

    def zscore(self, key: str, member: str) -> Optional[float]:
        if key not in self.data:
            return None
        return self.data[key].get(member)

    def exists(self, key: str) -> int:
        return 1 if key in self.data else 0


class LeaderboardService:
    """Service layer managing Redis Sorted Sets ranking registers and materialized database snapshots."""

    _redis_client = None

    @classmethod
    def get_redis_client(cls) -> Any:
        """Retrieves raw Redis client instance, falling back to MockRedis if offline or in testing."""
        if cls._redis_client is not None:
            return cls._redis_client

        # Check settings
        redis_url = getattr(settings, "REDIS_URL", None)
        if not redis_url or "test" in settings.DATABASES.get("default", {}).get("NAME", ""):
            # Force mock client in test mode or if Redis is not configured
            cls._redis_client = MockRedis()
            return cls._redis_client

        try:
            cls._redis_client = redis.from_url(redis_url, decode_responses=True)
            # Ping to assert active connection
            cls._redis_client.ping()
        except Exception as e:
            logger.warning(f"Failed to connect to Redis at {redis_url}, falling back to MockRedis: {str(e)}")
            cls._redis_client = MockRedis()

        return cls._redis_client

    @classmethod
    def _get_redis_key(cls, leaderboard_type: str, date_obj: date) -> str:
        """Derives the appropriate Redis key, isolating weekly and monthly periods automatically."""
        if leaderboard_type == LeaderboardType.WEEKLY_XP:
            year, week, _ = date_obj.isocalendar()
            return f"leaderboard:weekly_xp:{year}_w{week}"
        elif leaderboard_type == LeaderboardType.MONTHLY_XP:
            return f"leaderboard:monthly_xp:{date_obj.year}_m{date_obj.month:02d}"
        else:
            return f"leaderboard:{leaderboard_type}"

    @classmethod
    def update_user_score(cls, user_id: str, leaderboard_type: str, score: int, date_obj: Optional[date] = None) -> None:
        """Directly sets a user's absolute score in the Redis Sorted Set."""
        if date_obj is None:
            date_obj = timezone.localdate()
        
        client = cls.get_redis_client()
        key = cls._get_redis_key(leaderboard_type, date_obj)
        client.zadd(key, {str(user_id): float(score)})

    @classmethod
    def increment_user_score(cls, user_id: str, leaderboard_type: str, amount: int, date_obj: Optional[date] = None) -> None:
        """Atomically increments a user's score in the Redis Sorted Set."""
        if date_obj is None:
            date_obj = timezone.localdate()

        client = cls.get_redis_client()
        key = cls._get_redis_key(leaderboard_type, date_obj)
        client.zincrby(key, float(amount), str(user_id))

    @classmethod
    def get_user_rank(cls, user: User, leaderboard_type: str, date_obj: Optional[date] = None) -> Dict[str, Any]:
        """Retrieves a user's rank and score, falling back to PostgreSQL caches if Redis is missing data."""
        if date_obj is None:
            date_obj = timezone.localdate()

        client = cls.get_redis_client()
        key = cls._get_redis_key(leaderboard_type, date_obj)
        
        rank_idx = client.zrevrank(key, str(user.id))
        score = client.zscore(key, str(user.id))

        if rank_idx is not None and score is not None:
            return {
                "rank": rank_idx + 1,
                "score": int(score)
            }

        # Fallback to database
        ranking = UserRanking.objects.filter(user=user, leaderboard_type=leaderboard_type).first()
        if ranking:
            return {
                "rank": ranking.rank,
                "score": ranking.score
            }

        return {
            "rank": None,
            "score": 0
        }

    @classmethod
    def get_top_100_players(cls, leaderboard_type: str, date_obj: Optional[date] = None) -> List[Dict[str, Any]]:
        """Fetches top 100 ranking players from Redis, falling back to Postgres on cache miss."""
        if date_obj is None:
            date_obj = timezone.localdate()

        client = cls.get_redis_client()
        key = cls._get_redis_key(leaderboard_type, date_obj)

        raw_results = client.zrevrange(key, 0, 99, withscores=True)
        
        if raw_results:
            # Convert raw results (user_id_str, score) to full profile details
            user_ids = [item[0] for item in raw_results]
            users_map = {str(u.id): u for u in User.objects.filter(id__in=user_ids)}
            
            leaderboard_list = []
            for rank_idx, (user_id_str, score) in enumerate(raw_results):
                user_obj = users_map.get(user_id_str)
                leaderboard_list.append({
                    "rank": rank_idx + 1,
                    "user_id": user_id_str,
                    "username": user_obj.username if user_obj else "Unknown Player",
                    "avatar_url": user_obj.avatar_url if user_obj else None,
                    "score": int(score)
                })
            return leaderboard_list

        # Fallback to database UserRanking
        db_rankings = UserRanking.objects.filter(
            leaderboard_type=leaderboard_type
        ).select_related("user").order_by("rank")[:100]

        return [
            {
                "rank": item.rank,
                "user_id": str(item.user.id),
                "username": item.user.username,
                "avatar_url": item.user.avatar_url,
                "score": item.score
            }
            for item in db_rankings
        ]

    @classmethod
    @transaction.atomic
    def sync_ranks_from_redis_to_db(cls, leaderboard_type: str, date_obj: Optional[date] = None) -> None:
        """Pulls all ranks from Redis and updates the PostgreSQL UserRanking cache in bulk."""
        if date_obj is None:
            date_obj = timezone.localdate()

        client = cls.get_redis_client()
        key = cls._get_redis_key(leaderboard_type, date_obj)
        
        # Get all records from Redis
        raw_results = client.zrevrange(key, 0, -1, withscores=True)
        if not raw_results:
            return

        user_ids = [item[0] for item in raw_results]
        existing_rankings = {
            str(r.user_id): r for r in UserRanking.objects.filter(
                leaderboard_type=leaderboard_type, user_id__in=user_ids
            )
        }
        
        to_create = []
        to_update = []

        for rank_idx, (user_id_str, score) in enumerate(raw_results):
            rank = rank_idx + 1
            score_val = int(score)
            
            if user_id_str in existing_rankings:
                ranking_obj = existing_rankings[user_id_str]
                if ranking_obj.rank != rank or ranking_obj.score != score_val:
                    ranking_obj.rank = rank
                    ranking_obj.score = score_val
                    to_update.append(ranking_obj)
            else:
                to_create.append(
                    UserRanking(
                        user_id=user_id_str,
                        leaderboard_type=leaderboard_type,
                        score=score_val,
                        rank=rank
                    )
                )

        if to_create:
            UserRanking.objects.bulk_create(to_create)
        if to_update:
            UserRanking.objects.bulk_update(to_update, ["rank", "score", "updated_at"])

    @classmethod
    @transaction.atomic
    def generate_leaderboard_snapshot(cls, leaderboard_type: str, date_obj: date) -> LeaderboardSnapshot:
        """Generates a frozen daily/weekly/monthly snapshot and records timeline history for top players."""
        # 1. Sync Redis data to DB first to ensure consistent snapshots
        cls.sync_ranks_from_redis_to_db(leaderboard_type, date_obj)

        # 2. Get top 100 players
        top_players = cls.get_top_100_players(leaderboard_type, date_obj)

        # 3. Create snapshot record
        snapshot, created = LeaderboardSnapshot.objects.get_or_create(
            date=date_obj,
            leaderboard_type=leaderboard_type,
            defaults={"snapshot_data": top_players}
        )

        # 4. Insert historical ranking logs for these top 100 players
        history_records = []
        for player in top_players:
            history_records.append(
                RankingHistory(
                    user_id=player["user_id"],
                    leaderboard_type=leaderboard_type,
                    date=date_obj,
                    score=player["score"],
                    rank=player["rank"]
                )
            )

        if history_records:
            # Delete old history for safety, then bulk insert
            RankingHistory.objects.filter(date=date_obj, leaderboard_type=leaderboard_type).delete()
            RankingHistory.objects.bulk_create(history_records)

        return snapshot

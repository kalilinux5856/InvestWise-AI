import json
import time
from pathlib import Path
from datetime import datetime, timezone


class SentimentCache:

    def __init__(
        self,
        cache_dir="app/ml/sentiment/cache_data",
        ttl_seconds=3600,
    ):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.ttl_seconds = ttl_seconds

    def _cache_file(self, key: str) -> Path:
        return self.cache_dir / f"{key}.json"

    def get(self, key: str):

        cache_file = self._cache_file(key)

        if not cache_file.exists():
            return None

        try:

            with open(
                cache_file,
                "r",
                encoding="utf-8",
            ) as f:

                payload = json.load(f)

            created_at = payload.get(
                "created_at"
            )

            ttl = payload.get(
                "ttl_seconds",
                self.ttl_seconds,
            )

            if created_at:

                created_timestamp = (
                    datetime.fromisoformat(
                        created_at
                    ).timestamp()
                )

                if (
                    time.time()
                    - created_timestamp
                    > ttl
                ):

                    cache_file.unlink(
                        missing_ok=True
                    )

                    return None

            return payload.get("data")

        except (
            json.JSONDecodeError,
            OSError,
            ValueError,
        ):

            return None

    def set(
        self,
        key: str,
        data,
        ttl_seconds=None,
    ):

        cache_file = self._cache_file(key)

        if ttl_seconds is None:
            ttl_seconds = self.ttl_seconds

        payload = {
            "created_at": datetime.now(timezone.utc).isoformat(),
            "ttl_seconds": ttl_seconds,
            "data": data,
        }

        with open(
            cache_file,
            "w",
            encoding="utf-8",
        ) as f:

            json.dump(
                payload,
                f,
                indent=2,
                default=self._json_serializer,
            )

    @staticmethod
    def _json_serializer(obj):

        if isinstance(obj, datetime):
            return obj.isoformat()

        raise TypeError(
            f"Object of type "
            f"{type(obj).__name__} "
            f"is not JSON serializable"
        )
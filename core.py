
import json
import urllib.request
from abc import ABC, abstractmethod
from config import Config
from models import NewsArticle, BreakingNews



class BaseFetcher(ABC):


    @abstractmethod
    def fetch(self, query: str) -> list:
        pass

    def _parse_response(self, raw: str) -> list:

        try:
            clean = raw.replace("```json", "").replace("```", "").strip()
            return json.loads(clean)
        except Exception as e:
            print(f"Parse error: {e}")
            return []


class ClaudeFetcher(BaseFetcher):


    def __init__(self):
        self._api_url   = Config.API_URL
        self._headers   = Config.get_headers()
        self._model     = Config.MODEL
        self._max_tokens = Config.MAX_TOKENS

    def _build_prompt(self, query: str) -> str:
        return f"""You are a news aggregator. Generate 6 realistic news articles about: "{query}".

Return ONLY a JSON array. No markdown, no explanation.
Format:
[
  {{
    "title": "...",
    "category": "technology",
    "summary": "2-3 sentence summary.",
    "content": "4-5 sentence full article.",
    "source": "Reuters",
    "time": "2 hours ago",
    "is_breaking": false
  }}
]

Categories: technology, world, business, science, health.
Make articles realistic and diverse. Mix categories."""

    def fetch(self, query: str) -> list:

        try:
            payload = json.dumps({
                "model"     : self._model,
                "max_tokens": self._max_tokens,
                "messages"  : [
                    {"role": "user", "content": self._build_prompt(query)}
                ]
            }).encode("utf-8")

            req = urllib.request.Request(
                self._api_url,
                data=payload,
                headers=self._headers,
                method="POST"
            )

            with urllib.request.urlopen(req) as response:
                data = json.loads(response.read().decode("utf-8"))
                raw_text = data["content"][0]["text"]
                return self._parse_response(raw_text)

        except Exception as e:
            print(f"Fetch error: {e}")
            return []



class BaseFilter(ABC):


    @abstractmethod
    def filter(self, articles: list) -> list:
        pass


class AllFilter(BaseFilter):

    def filter(self, articles: list) -> list:
        return articles


class CategoryFilter(BaseFilter):


    def __init__(self, category: str):
        self._category = category.lower()

    def filter(self, articles: list) -> list:
        return [
            a for a in articles
            if a.category.lower() == self._category
        ]


class BreakingFilter(BaseFilter):


    def filter(self, articles: list) -> list:
        return [
            a for a in articles
            if isinstance(a, BreakingNews) and a._is_urgent
        ]


class KeywordFilter(BaseFilter):


    def __init__(self, keyword: str):
        self._keyword = keyword.lower()

    def filter(self, articles: list) -> list:
        return [
            a for a in articles
            if self._keyword in a.title.lower()
            or self._keyword in a.summary.lower()
        ]



class NewsAggregator:


    def __init__(self, fetcher: BaseFetcher = None):
        self._fetcher  = fetcher or ClaudeFetcher()
        self._articles = []

    def _build_article(self, data: dict):

        if data.get("is_breaking"):
            return BreakingNews(
                title    = data.get("title", ""),
                source   = data.get("source", "Unknown"),
                category = data.get("category", "world"),
                summary  = data.get("summary", ""),
                content  = data.get("content", ""),
                time     = data.get("time", "Just now"),
                is_urgent= True
            )
        return NewsArticle(
            title    = data.get("title", ""),
            source   = data.get("source", "Unknown"),
            category = data.get("category", "world"),
            summary  = data.get("summary", ""),
            content  = data.get("content", ""),
            time     = data.get("time", "Just now")
        )

    def get_news(self, query: str = None) -> list:

        query = query or Config.DEFAULT_QUERY
        print(f"Fetching news for: '{query}'...")

        raw_list = self._fetcher.fetch(query)

        self._articles = [
            self._build_article(item)
            for item in raw_list
            if item.get("title")
        ]

        print(f"{len(self._articles)}  article ")
        return self._articles

    def filter_by(self, filter_type: str = "all",
                  value: str = "") -> list:

        filters = {
            "all"     : AllFilter(),
            "category": CategoryFilter(value),
            "breaking": BreakingFilter(),
            "keyword" : KeywordFilter(value),
        }
        active_filter = filters.get(filter_type, AllFilter())
        return active_filter.filter(self._articles)

    def get_all(self) -> list:

        return self._articles

    def count(self) -> int:

        return len(self._articles)

    def to_dict_list(self) -> list:

        return [a.to_dict() for a in self._articles]


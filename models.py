
from abc import ABC, abstractmethod
from datetime import datetime



class BaseArticle(ABC):


    def __init__(self, title: str, source: str):
        self._title = title
        self._source = source
        self._created_at = datetime.now().strftime("%d %b %Y, %I:%M %p")


    @abstractmethod
    def display(self) -> str:
        pass

    @abstractmethod
    def to_dict(self) -> dict:
        pass


    @property
    def title(self):
        return self._title

    @property
    def source(self):
        return self._source

    @property
    def created_at(self):
        return self._created_at

    def __str__(self):
        return f"[{self._source}] {self._title}"



class NewsArticle(BaseArticle):


    def __init__(self, title: str, source: str,
                 category: str, summary: str,
                 content: str, time: str):

        super().__init__(title, source)   # Parent class-এর __init__ call
        self._category = category
        self._summary  = summary
        self._content  = content
        self._time     = time


    def display(self) -> str:
        return (
            f"\n{'='*50}\n"
            f" : {self._title}\n"
            f": {self._category.upper()}\n"
            f"      : {self._time}\n"
            f"   : {self._source}\n"
            f"  : {self._summary}\n"
            f": {self._content}\n"
            f"{'='*50}"
        )

    def to_dict(self) -> dict:
        return {
            "title"    : self._title,
            "category" : self._category,
            "summary"  : self._summary,
            "content"  : self._content,
            "source"   : self._source,
            "time"     : self._time,
            "created_at": self._created_at
        }


    @property
    def category(self):
        return self._category

    @property
    def summary(self):
        return self._summary

    @property
    def content(self):
        return self._content

    @property
    def time(self):
        return self._time



class BreakingNews(NewsArticle):


    def __init__(self, title, source, category,
                 summary, content, time, is_urgent=True):

        super().__init__(title, source, category, summary, content, time)
        self._is_urgent = is_urgent


    def display(self) -> str:
        urgent_tag = "🔴 BREAKING" if self._is_urgent else "🟡 UPDATE"
        return f"{urgent_tag}\n" + super().display()

    def to_dict(self) -> dict:
        data = super().to_dict()
        data["is_urgent"] = self._is_urgent
        data["type"] = "breaking"
        return data

import json
from abc import ABC, abstractmethod
from models import NewsArticle, BreakingNews



class BaseRenderer(ABC):


    def __init__(self):
        self._output = ""

    @abstractmethod
    def render(self, articles: list) -> str:

        pass

    @abstractmethod
    def render_single(self, article) -> str:

        pass

    def get_output(self) -> str:

        return self._output

    def _get_category_color(self, category: str) -> str:

        colors = {
            "technology": "#185FA5",
            "world"     : "#0F6E56",
            "business"  : "#854F0B",
            "science"   : "#534AB7",
            "health"    : "#993C1D",
        }
        return colors.get(category.lower(), "#444441")

    def _get_category_bg(self, category: str) -> str:

        backgrounds = {
            "technology": "#E6F1FB",
            "world"     : "#E1F5EE",
            "business"  : "#FAEEDA",
            "science"   : "#EEEDFE",
            "health"    : "#FAECE7",
        }
        return backgrounds.get(category.lower(), "#F1EFE8")



class HTMLRenderer(BaseRenderer):


    def render_single(self, article) -> str:

        is_breaking = isinstance(article, BreakingNews)
        breaking_badge = (
            '<span style="background:#FCEBEB;color:#A32D2D;'
            'font-size:11px;padding:2px 8px;border-radius:999px;'
            'margin-right:6px;font-weight:500;">🔴 BREAKING</span>'
            if is_breaking else ""
        )

        cat_color = self._get_category_color(article.category)
        cat_bg    = self._get_category_bg(article.category)

        return f"""
        <div class="news-card" onclick="showDetail(this)"
             data-title="{article.title}"
             data-content="{article.content}"
             data-category="{article.category}"
             data-source="{article.source}"
             data-time="{article.time}">

            {breaking_badge}
            <span class="category-badge"
                  style="background:{cat_bg};color:{cat_color};">
                {article.category.capitalize()}
            </span>

            <h3 class="card-title">{article.title}</h3>
            <p class="card-summary">{article.summary}</p>

            <div class="card-meta">
                <span>🕐 {article.time}</span>
                <span>·</span>
                <span>📰 {article.source}</span>
            </div>
        </div>
        """

    def render(self, articles: list) -> str:

        if not articles:
            return '<p class="no-news"> </p>'

        cards = "".join(self.render_single(a) for a in articles)
        self._output = f'<div class="news-grid">{cards}</div>'
        return self._output

    def render_stats(self, articles: list) -> dict:

        categories = {}
        for a in articles:
            categories[a.category] = categories.get(a.category, 0) + 1

        return {
            "total"     : len(articles),
            "breaking"  : sum(1 for a in articles if isinstance(a, BreakingNews)),
            "categories": categories
        }



class JSONRenderer(BaseRenderer):


    def __init__(self, indent: int = 2):
        super().__init__()
        self._indent = indent   # Encapsulation

    def render_single(self, article) -> str:

        return json.dumps(article.to_dict(), ensure_ascii=False,
                          indent=self._indent)

    def render(self, articles: list) -> str:

        data = [a.to_dict() for a in articles]
        self._output = json.dumps(
            {"total": len(data), "articles": data},
            ensure_ascii=False,
            indent=self._indent
        )
        return self._output

    def render_to_dict(self, articles: list) -> dict:

        return {
            "total"   : len(articles),
            "articles": [a.to_dict() for a in articles]
        }



class ConsoleRenderer(BaseRenderer):


    def render_single(self, article) -> str:

        return article.display()

    def render(self, articles: list) -> str:

        if not articles:
            return "newsless"

        lines = [
            f"\n{'━'*55}",
            f"   {len(articles)} ",
            f"{'━'*55}"
        ]

        for i, article in enumerate(articles, 1):
            lines.append(f"\n[{i}] {self.render_single(article)}")

        self._output = "\n".join(lines)
        print(self._output)
        return self._output



class RendererFactory:


    _renderers = {
        "html"   : HTMLRenderer,
        "json"   : JSONRenderer,
        "console": ConsoleRenderer,
    }

    @classmethod
    def get_renderer(cls, render_type: str = "html") -> BaseRenderer:

        renderer_class = cls._renderers.get(render_type.lower())
        if not renderer_class:
            raise ValueError(
                f"Unknown renderer: '{render_type}'. "
                f"Choose from: {list(cls._renderers.keys())}"
            )
        return renderer_class()

    @classmethod
    def available(cls) -> list:

        return list(cls._renderers.keys())
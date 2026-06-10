
from flask import Flask, request, jsonify, render_template
from config import Config
from core import NewsAggregator
from renderer import RendererFactory



class NewsPortalApp:


    def __init__(self):
        self._app        = Flask(__name__)
        self._aggregator = NewsAggregator()
        self._html_renderer = RendererFactory.get_renderer("html")
        self._json_renderer = RendererFactory.get_renderer("json")
        self._register_routes()


    def _register_routes(self):



        @self._app.route("/")
        def index():
            return render_template("index.html",
                                   app_name=Config.APP_NAME)


        @self._app.route("/api/news", methods=["GET"])
        def get_news():

            query = request.args.get("query", Config.DEFAULT_QUERY)

            articles = self._aggregator.get_news(query)

            renderer = self._json_renderer
            data     = renderer.render_to_dict(articles)

            return jsonify({
                "success": True,
                "query"  : query,
                "total"  : data["total"],
                "articles": data["articles"]
            })

        # ── Filter API ─────────────────────────
        @self._app.route("/api/news/filter", methods=["GET"])
        def filter_news():

            filter_type = request.args.get("type", "all")
            value       = request.args.get("value", "")

            filtered = self._aggregator.filter_by(filter_type, value)
            data     = self._json_renderer.render_to_dict(filtered)

            return jsonify({
                "success"    : True,
                "filter_type": filter_type,
                "value"      : value,
                "total"      : data["total"],
                "articles"   : data["articles"]
            })


        @self._app.route("/api/stats", methods=["GET"])
        def get_stats():

            articles = self._aggregator.get_all()
            stats    = self._html_renderer.render_stats(articles)

            return jsonify({
                "success": True,
                "stats"  : stats
            })


        @self._app.route("/api/news/<int:index>", methods=["GET"])
        def get_single(index):

            articles = self._aggregator.get_all()

            if index < 0 or index >= len(articles):
                return jsonify({
                    "success": False,
                    "error"  : f"Article {index} "
                }), 404

            return jsonify({
                "success": True,
                "article": articles[index].to_dict()
            })


        @self._app.route("/api/health", methods=["GET"])
        def health():

            return jsonify({
                "success"   : True,
                "status"    : "running",
                "app"       : Config.APP_NAME,
                "total_news": self._aggregator.count(),
                "renderers" : RendererFactory.available()
            })


        @self._app.errorhandler(404)
        def not_found(e):
            return jsonify({"success": False, "error": "Route newsless"}), 404

        @self._app.errorhandler(500)
        def server_error(e):
            return jsonify({"success": False, "error": "Server error "}), 500


    def run(self):

        print(f"""

       {Config.APP_NAME} running       

  URL  : http://localhost:{Config.APP_PORT}       
  Debug: {Config.DEBUG_MODE}                    


Available Routes:
  GET  /                          → Home Page
  GET  /api/news?query=...        → News 
  GET  /api/news/filter?type=...  → Filter 
  GET  /api/news/<index>          → Article
  GET  /api/stats                 → Statistics
  GET  /api/health                → Health Check
        """)

        self._app.run(
            host ="0.0.0.0",
            port =Config.APP_PORT,
            debug=Config.DEBUG_MODE
        )

    def get_flask_app(self):

        return self._app


class Config:



    API_URL = "https://newsdata.io/api/1/latest?apikey=pub_0c202ea1f80d4bee97a626718205d649&q=api"
    API_KEY = "pub_0c202ea1f80d4bee97a626718205d649"
    MODEL   = "claude-sonnet-4-20250514"
    MAX_TOKENS = 1500


    APP_NAME    = "NewsPulse"
    APP_PORT    = 5000
    DEBUG_MODE  = True


    CATEGORIES = ["technology", "world", "business", "science", "health"]


    DEFAULT_QUERY = "latest news today"

    @classmethod
    def get_headers(cls):

        return {
            "Content-Type": "application/json",
            "x-api-key": cls.API_KEY,
            "anthropic-version": "2023-06-01"
        }
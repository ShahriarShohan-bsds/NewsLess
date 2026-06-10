
import sys
import os
from app import NewsPortalApp
from config import Config


def check_api_key():

    if Config.API_KEY == "a004b094f3814217b8a73a86386d2572" or not Config.API_KEY:
        print("=" * 50)
        print("  ERROR: API key set ")
        print("  config.py  API_KEY ")
        print("=" * 50)
        sys.exit(1)


def check_templates():

    template_path = os.path.join(os.path.dirname(__file__), "templates", "index.html")
    if not os.path.exists(template_path):
        print("=" * 50)
        print("  ERROR: templates/index.html ")
        print("  'templates' folder  index.html ")
        print("=" * 50)
        sys.exit(1)


def print_banner():
    print("""

         NewsPulse — Starting Up          

                                        
   URL   →  http://localhost:5000         
   API   →  /api/news?query=...           
  Filter→  /api/news/filter?type=...     
  Health→  /api/health                   
                                          

    """)


if __name__ == "__main__":
    check_api_key()
    check_templates()
    print_banner()

    portal = NewsPortalApp()
    portal.run()
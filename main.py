from bs4 import BeautifulSoup
from pathlib import Path
import requests

CACHE_PATH = Path("cache/catalogue-page-1.html")
USER_AGENT = "FlyRankInternshipA9/1.0 https://github.com/Limkurt/polite-web-scraper.git"
URL = "https://books.toscrape.com/"

def get_html(url: str = URL, cache_path: Path = CACHE_PATH, force_refresh: bool = False) -> str:
  if cache_path.exists() and not force_refresh:
     return cache_path.read_text(encoding="utf-8")

  response = requests.get(URL, headers={"User-Agent": USER_AGENT}, timeout=15)
  response.raise_for_status()
  html = response.text

  cache_path.parent.mkdir(parents=True, exist_ok=True)
  cache_path.write_text(html, encoding="utf-8")
  return html

def main():
  html = get_html()
  return BeautifulSoup(html, "html.parser")

if __name__ == "__main__":
    main()

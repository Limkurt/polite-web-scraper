from bs4 import BeautifulSoup
from pathlib import Path
from urllib.parse import urljoin, urlparse
import requests
import time

CACHE_PATH = Path("cache")
CACHE_PATH.mkdir(exist_ok=True)

USER_AGENT = "FlyRankInternshipA9/1.0 https://github.com/Limkurt/polite-web-scraper.git"
URL = "https://books.toscrape.com/"
   
def get_html(url: str, session: requests.Session, force_refresh: bool = False) -> str:
  slug = urlparse(url).path.strip("/").replace("/", "-") or "catalogue-page-1.html"
  cache_path = CACHE_PATH / (slug if slug.endswith(".html")else f"{slug}.html")

  if cache_path.exists() and not force_refresh:
     return cache_path.read_text(encoding="utf-8")

  response = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=15)
  response.raise_for_status()
  cache_path.write_text(response.text, encoding="utf-8")
  time.sleep(1)
  return response.text


def scrape_catalogue(start_url: str, max_pages: int = 3) -> list:
  session = requests.Session()
  url, results = start_url, []

  for _ in range(max_pages):
     soup = BeautifulSoup(get_html(url, session), "html.parser")

     books_url = [urljoin(URL, link.a.get('href')) for link in soup.find_all(class_ = "image_container")]

     if not books_url:
        break
     results.extend(books_url)

     next_link = soup.select_one("li.next > a")
     if not next_link or not next_link.get("href"):
        break
     url = urljoin(url, next_link["href"])

  return results

def main():
  print(f"catalogue_pages={sum(1 for entry in CACHE_PATH.iterdir())}, discovered={len(scrape_catalogue(URL))}")

if __name__ == "__main__":
    main()

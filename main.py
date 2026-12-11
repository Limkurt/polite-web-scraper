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

  response = session.get(url, headers={"User-Agent": USER_AGENT}, timeout=15)
  response.raise_for_status()
  cache_path.write_text(response.text, encoding="utf-8")
  time.sleep(1)
  return response.text


def scrape_catalogue(start_url: str, max_pages: int = 3) -> list:
  session = requests.Session()
  url, results = start_url, []

  for _ in range(max_pages):
    soup = BeautifulSoup(get_html(url, session), "html.parser")

    book_urls = [urljoin(url, link.a.get('href')) for link in soup.find_all(class_ = "image_container")]

    if not book_urls:
      break

    for book_url in book_urls:
      inner_session = requests.Session()
      book_details = BeautifulSoup(get_html(book_url, inner_session), "html.parser")
      main = book_details.select_one("div.col-sm-6.product_main")

      items = [{
            "title": main.h1.get_text(strip=True),
            "product_url": book_url,
            "price_text": main.select_one("p.price_color").get_text(strip=True),
            "availability_text": main.select_one("p.instock.availability").get_text(strip=True),
            "rating_text": next((c for c in main.select_one("p.star-rating")["class"] if c != "star-rating"), None),
            "description": desc.get_text(strip=True) if (desc := book_details.select_one("div#product_description + p")) else None,
            "source_page": url,
            "fetched_at": time.ctime()
        }]
      
      results.extend(items)

    next_link = soup.select_one("li.next > a")
    if not next_link or not next_link.get("href"):
      break
    url = urljoin(url, next_link["href"])

  return results

def main():
  # print(f"catalogue_pages={sum(1 for entry in CACHE_PATH.iterdir())}, discovered={len(scrape_catalogue(URL))}")
  print(f"detail_pages={len(scrape_catalogue(URL))}, {scrape_catalogue(URL)[:4]}")

if __name__ == "__main__":
    main()

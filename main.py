from bs4 import BeautifulSoup
from pathlib import Path
from urllib.parse import urljoin, urlparse
from pydantic import BaseModel, TypeAdapter, ValidationError, HttpUrl, Field, field_validator
from datetime import datetime, timezone, timedelta

import requests
import json, time


CACHE_PATH = Path("cache")
CACHE_PATH.mkdir(exist_ok=True)
OUTPUT_PATH = Path("output")
OUTPUT_PATH.mkdir(exist_ok=True)

USER_AGENT = "FlyRankInternshipA9/1.0 https://github.com/Limkurt/polite-web-scraper.git"
URL = "https://books.toscrape.com/"

class Book(BaseModel):
  title: str
  product_url: HttpUrl
  price_gbp: float = Field(ge=0, allow_inf_nan=False)
  availability_text: str
  rating_text: str
  description: str | None
  source_page: HttpUrl
  fetched_at: datetime

  @field_validator("price_gbp", mode="before")
  @classmethod
  def parse_price(cls, value):
    if isinstance(value, str):
      return value.strip().removeprefix("Â£").replace(",", "")
    return value

def get_html(url: str, session: requests.Session, stats: dict, force_refresh: bool = False) -> str:
  slug = urlparse(url).path.strip("/").replace("/", "-") or "catalogue-page-1.html"
  cache_path = CACHE_PATH / (slug if slug.endswith(".html")else f"{slug}.html")

  if cache_path.exists() and not force_refresh:
     stats["cache_hits"] += 1
     return cache_path.read_text(encoding="utf-8")

  max_retries = 3
  backoff_seconds = 1

  for attempt in range(max_retries + 1):
    try:
      response = session.get(url, headers={"User-Agent": USER_AGENT}, timeout=15)
      response.raise_for_status()
      break
    except requests.exceptions.HTTPError as e:
      status = e.response.status_code if e.response is not None else None
      if status is not None and 500 <= status < 600 and attempt < max_retries:
        time.sleep(backoff_seconds * (2**attempt))
        continue
      return ""

  cache_path.write_text(response.text, encoding="utf-8")
  time.sleep(500)
  return response.text


def parse_book(html: str, book_url: str, source_page: str) -> Book:
  soup = BeautifulSoup(html, "html.parser")
  main = soup.select_one("div.product_main")
  desc = soup.select_one("div#product_description + p")
  rating = main.select_one("p.star-rating")["class"]

  return Book(
    title=main.h1.get_text(strip=True),
    product_url=book_url,
    price_gbp=main.select_one("p.price_color").get_text(strip=True),
    availability_text=main.select_one("p.instock.availability").get_text(strip=True),
    rating_text=next((c for c in rating if c != "star-rating"), None),
    description=desc.get_text(strip=True) if desc else None,
    source_page=source_page,
    fetched_at=datetime.now(timezone(timedelta(hours=8)))
  )

def scrape_catalogue(start_url: str, max_pages: int = 3) -> list:
  start_time = datetime.now(timezone(timedelta(hours=8)))
  t0 = time.perf_counter()

  url, results, errors, seen = start_url, [], [], set()

  stats = {
    "pages_fetched": 0,
    "cache_hits": 0,
    "valid_records": 0,
    "invalid_records": 0,
    "failed_pages": 0
  }

  with requests.Session() as session:
    for page in range(max_pages):
      soup = BeautifulSoup(get_html(url, session, stats), "html.parser")
      links = soup.select(".image_container > a")
      if not links:
        stats["failed_pages"] = max_pages - page
        break
      stats["pages_fetched"] += 1

      for link in links:
        book_url = urljoin(url, link["href"])
        if book_url in seen:
          continue
        seen.add(book_url)

        try:
          html = get_html(book_url, session, stats)
          results.append(parse_book(html, book_url, url))
          stats["valid_records"] += 1
        except (requests.RequestException, ValidationError,
                AttributeError, TypeError, KeyError) as e:
          errors.append({"url": book_url, "error": str(e)})
          stats["invalid_records"] += 1
        
      next_link = soup.select_one("li.next > a")
      if not next_link:
        break
      url = urljoin(url, next_link["href"])

  report = {
    "start_time": str(start_time),
    "duration": f"{round(time.perf_counter() - t0, 2)}s",
  }

  (OUTPUT_PATH / "book.json").write_bytes(
    TypeAdapter(list[Book]).dump_json(results, indent=2)
  )
  (OUTPUT_PATH / "errors.json").write_text(
    json.dumps(errors, indent=2), encoding="utf-8"
  )

  (OUTPUT_PATH / "run-report.json").write_text(
    json.dumps([report | stats], indent=2), encoding="utf-8"
  )

  return results, errors

def main():
  results, errors = scrape_catalogue(URL)
  first = results[0] if results else None
  print(f"detail_pages={len(results)}, errors={len(errors)}")
  print(first)

if __name__ == "__main__":
    main()

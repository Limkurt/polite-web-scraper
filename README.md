# polite-web-scraper

## Target classification
This is inteded to be used on `www.books.toscrape.com` and intends to scrape a the first 3 catalogue pages only visiting all 60 book pages. 

This site was chosen since it is specifically built to be learning ground for web scraping. This is further proven by the site not having a `robots.txt`.

## Stack

- **Python**
- **Request**
- **Beautifulsoup**
- **Pydantic**

## Setup

Install [![uv](https://docs.astral.sh/uv/getting-started/installation/)]

```bash
# Install required python version and all dependencies.
uv sync 

# Run program
uv run python main.py
```

## Schema

```python
class Book(BaseModel):
  title: str
  product_url: HttpUrl
  price_gbp: float = Field(ge=0, allow_inf_nan=False)
  availability_text: str
  rating_text: str
  description: str | None
  source_page: HttpUrl
  fetched_at: datetime
```

## Politeness Rules

This web scraper always introduces itself with given header, have sufficient delay and timeout to not overload traffic, and cache webpages to not repeatedly request data from the website.

## Limitation

This web scraper it designed for `www.books.toscrape.com` and only applicable for it without modification.

## Example Output

```JSON

## Retrieve Book Details
  {
    "title": "A Light in the Attic",
    "product_url": "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html",
    "price_gbp": 51.77,
    "availability_text": "In stock (22 available)",
    "rating_text": "Three",
    "description": "It's hard to imagine a world without A Light in the Attic. This now-classic collection of poetry and drawings from Shel Silverstein celebrates its 20th anniversary with this special edition. Silverstein's humorous and creative verse can amuse the dowdiest of readers. Lemon-faced adults and fidgety kids sit still and read these rhythmic words and laugh and smile and love th It's hard to imagine a world without A Light in the Attic. This now-classic collection of poetry and drawings from Shel Silverstein celebrates its 20th anniversary with this special edition. Silverstein's humorous and creative verse can amuse the dowdiest of readers. Lemon-faced adults and fidgety kids sit still and read these rhythmic words and laugh and smile and love that Silverstein. Need proof of his genius? RockabyeRockabye baby, in the treetopDon't you know a treetopIs no safe place to rock?And who put you up there,And your cradle, too?Baby, I think someone down here'sGot it in for you. Shel, you never sounded so good. ...more",
    "source_page": "https://books.toscrape.com/",
    "fetched_at": "2026-12-15T21:31:24.903126+08:00"
  }

# run-report output
[
  {
    "start_time": "2026-12-15 21:31:24.810392+08:00",
    "duration": "14.06s",
    "pages_fetched": 3,
    "cache_hits": 55,
    "valid_records": 60,
    "invalid_records": 0,
    "failed_pages": 0
  }
]
```

> "I will not reuse this code on another site without checking its rules and terms first."
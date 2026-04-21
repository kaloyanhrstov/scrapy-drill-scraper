# Scrapy Spider – Mr. Bricolage (Drills Category)

## Overview
This project is a Scrapy spider that extracts all products from the drills category of mr-bricolage.bg.

It collects structured product data using the website's internal API instead of parsing HTML.

---

## Extracted Data

For each product:

- Title
- Price (current & old)
- Rating
- Number of reviews
- Images (high quality)
- Technical specifications (specs_table)

### Bonus:
- Availability per store
- Best store (highest stock)
- Brand added to title (if missing)

---

## Data Source & Approach

The website is dynamically rendered, so product data is not present in the raw HTML.

Instead of using CSS selectors, the scraper uses the website’s internal API, discovered via browser DevTools (Network tab).

Pagination required a stable sorting parameter (`price-asc`) to ensure all products were retrieved.
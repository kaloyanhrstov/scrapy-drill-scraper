import scrapy
import json
from drillscraper.items import DrillscraperItem


class DrillspiderSpider(scrapy.Spider):
    name = "drillspider"
    allowed_domains = ["api.mr-bricolage.bg"]

    headers = {
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0",
        "Referer": "https://mr-bricolage.bg/",
    }


    def start_requests(self):
        url = (
            "https://api.mr-bricolage.bg/occ/v2/bricolage-spa/"
            "categories/006003013/products/all"
            "?fields=FULL&pageSize=30&currentPage=0&sort=price-asc"
            "&query=&lang=bg&curr=EUR"
        )

        yield scrapy.Request(url, callback=self.parse, headers=self.headers, meta={"current_page": 0})


    def safe_json(self, response):
        try:
            return response.json()
        except Exception:
            try:
                return json.loads(response.text)
            except Exception:
                return None


    def parse(self, response):
        data = self.safe_json(response)

        if not data:
            self.logger.error(f"Invalid category response: {response.url}")
            return

        for product in data.get("products", []):

            item = DrillscraperItem()

            item["title"] = product.get("name", "").strip()

            price = product.get("price", {})
            strike = product.get("strikePrice", {})

            item["price"] = {
                "current": price.get("value"),
                "old": strike.get("value"),
            }

            item["ratings"] = product.get("averageRating")
            item["reviews_count"] = product.get("numberOfReviews")

            product_code = product.get("code")
            if not product_code:
                continue

            product_url = (
                "https://api.mr-bricolage.bg/occ/v2/bricolage-spa/"
                f"products/{product_code}"
                "?fields=code,name,images(galleryIndex,FULL),"
                "price(FULL),strikePrice(FULL),classifications,"
                "averageRating,numberOfReviews,manufacturer"
                "&lang=bg&curr=EUR"
            )

            yield scrapy.Request(
                product_url,
                callback=self.parse_product,
                headers=self.headers,
                meta={"item": item, "product_code": product_code},
            )

        current_page = response.meta.get("current_page", 0)
        products = data.get("products", [])

        if products:

            next_page = current_page + 1

            next_url = (
                "https://api.mr-bricolage.bg/occ/v2/bricolage-spa/"
                "categories/006003013/products/all"
                f"?fields=FULL&pageSize=30&currentPage={next_page}"
                f"&sort=price-asc&query=&lang=bg&curr=EUR"
            )

            yield scrapy.Request(
                next_url,
                callback=self.parse,
                headers=self.headers,
                meta={"current_page": next_page},
            )

    def parse_product(self, response):
        item = response.meta["item"]
        product_code = response.meta["product_code"]

        data = self.safe_json(response)

        if not data:
            yield item
            return

        item["ratings"] = data.get("averageRating")
        item["reviews_count"] = data.get("numberOfReviews")

        images = []
        for img in data.get("images", []):
            url = img.get("url")
            fmt = img.get("format")

            if not url:
                continue

            if fmt not in ["zoom", "superZoom"]:
                continue

            if not url.startswith("http"):
                url = "https://api.mr-bricolage.bg" + url

            images.append(url)

        item["images"] = list(dict.fromkeys(images))

        specs = {}

        for classification in data.get("classifications", []):
            for feature in classification.get("features", []):
                name = feature.get("name")
                values = [
                    v.get("value")
                    for v in feature.get("featureValues", [])
                    if v.get("value")
                ]

                if name and values:
                    specs[name] = ", ".join(values)

        item["specs_table"] = specs

        brand = specs.get("Марка")
        if brand and brand.lower() not in item["title"].lower():
            item["title"] = f"{brand} {item['title']}"

        stock_url = (
            "https://api.mr-bricolage.bg/occ/v2/bricolage-spa/"
            f"products/{product_code}/stock"
            "?longitude=0&latitude=0"
            "&fields=stores(displayName,stockInfo(FULL))"
            "&lang=bg&curr=EUR"
        )

        yield scrapy.Request(
            stock_url,
            callback=self.parse_stock,
            headers=self.headers,
            meta={"item": item},
        )


    def parse_stock(self, response):
        item = response.meta["item"]

        data = self.safe_json(response)

        if not data:
            item["availability"] = []
            item["best_store"] = None
            yield item
            return

        stores = data.get("stores", [])

        availability = []
        best_store = None
        max_stock = -1

        for store in stores:
            name = store.get("displayName")

            stock_info = store.get("stockInfo", {})
            stock_level = stock_info.get("stockLevel", 0)
            stock_text = stock_info.get("stockLevelStatusText")

            availability.append(f"{name}: {stock_text}")

            if stock_level is not None and stock_level > max_stock:
                max_stock = stock_level
                best_store = name

        item["availability"] = availability
        item["best_store"] = best_store

        yield item
    
import scrapy


class DrillscraperItem(scrapy.Item):
    title = scrapy.Field()
    price = scrapy.Field()
    ratings = scrapy.Field()
    reviews_count = scrapy.Field()
    images = scrapy.Field()
    specs_table = scrapy.Field()
    availability = scrapy.Field()
    best_store = scrapy.Field()
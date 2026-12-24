import scrapy
from crawler_lab.items import BookItem
from scrapy import signals

class BooksSpider(scrapy.Spider):
    name = "books"
    allowed_domains = ["books.toscrape.com"]
    start_urls = ["https://books.toscrape.com/catalogue/page-1.html"]

    def parse(self, response):
        # 1. 解析当前页的每本书
        for card in response.css("article.product_pod"):
            yield BookItem(
                title=card.css("h3 a::attr(title)").get(),
                price=card.css("p.price_color::text").get(),
                rating=card.css("p.star-rating::attr(class)").get(),
                availability=card.css("p.instock.availability::text").get().strip(),
                url=response.urljoin(card.css("h3 a::attr(href)").get()),
            )
        # 2. 找下一页，递归调度
        nxt = response.css("li.next a::attr(href)").get()
        if nxt:
            yield response.follow(nxt, callback=self.parse)



    # ---- 以下写在 BooksSpider 类内部 ----

    @classmethod
    def from_crawler(cls, crawler, *args, **kwargs):
        spider = super(BooksSpider, cls).from_crawler(crawler, *args, **kwargs)
        crawler.signals.connect(spider.on_item, signal=signals.item_scraped)
        crawler.signals.connect(spider.on_close, signal=signals.spider_closed)
        return spider

    def on_item(self, item, response, spider):
        self.crawler.stats.inc_value("custom/items_ok")

    def on_close(self, spider, reason):
        self.logger.info("spider closed: %s", reason)
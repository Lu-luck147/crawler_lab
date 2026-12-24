# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
from itemadapter import ItemAdapter


class CrawlerLabPipeline:
    def process_item(self, item, spider):
        return item
import re
from scrapy.exceptions import DropItem


RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


class CleanPipeline:
    """把 £51.77 转成 51.77，把 star-rating Three 转成 3"""

    def process_item(self, item, spider):
        m = re.search(r"[\d.]+", item.get("price") or "")
        item["price"] = float(m.group()) if m else None

        cls = (item.get("rating") or "").split()
        item["rating"] = RATING_MAP.get(cls[-1]) if cls else None
        return item


class ValidatePipeline:
    """必填字段为空、或价格离谱的，直接丢弃并计数"""
    REQUIRED = ("title", "price", "url")

    def __init__(self):
        self.dropped = 0

    def process_item(self, item, spider):
        if any(not item.get(k) for k in self.REQUIRED):
            self.dropped += 1
            raise DropItem(f"missing field: {item.get('url')}")
        if not (0 < item["price"] < 1000):
            self.dropped += 1
            raise DropItem(f"price out of range: {item['price']}")
        return item

    def close_spider(self, spider):
        spider.logger.info("ValidatePipeline dropped %s items", self.dropped)


class JsonWriterPipeline:
    """先写文件，验证整条链路；D9 再换成 MySQL"""

    def open_spider(self, spider):
        self.file = open("data/books.jsonl", "w", encoding="utf-8")

    def process_item(self, item, spider):
        import json
        self.file.write(json.dumps(dict(item), ensure_ascii=False) + "\n")
        return item

    def close_spider(self, spider):
        self.file.close()
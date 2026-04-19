import os

BOT_NAME = "bmw_scraper"

SPIDER_MODULES = ["bmw_scraper.spiders"]
NEWSPIDER_MODULE = "bmw_scraper.spiders"

ADDONS = {}


ROBOTSTXT_OBEY = False

# Concurrency and throttling settings
AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 1.0
AUTOTHROTTLE_MAX_DELAY = 10.0
AUTOTHROTTLE_TARGET_CONCURRENCY = 1.0

CONCURRENT_REQUESTS = 20
CONCURRENT_REQUESTS_PER_DOMAIN = 4
DOWNLOAD_DELAY = 1

# Headers
DEFAULT_REQUEST_HEADERS = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-GB,en;q=0.9",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
}

# Downloader middlewares
DOWNLOADER_MIDDLEWARES = {
    "scrapy.downloadermiddlewares.useragent.UserAgentMiddleware": None,
    "bmw_scraper.middlewares.RandomUserAgentMiddleware": 400,
}


# Configure item pipelines
ITEM_PIPELINES = {
    "bmw_scraper.pipelines.ValidationPipeline": 100,
    "bmw_scraper.pipelines.SQLitePipeline": 200,
}

SQLITE_DB_PATH = os.environ.get("SQLITE_DB_PATH", "bmw_cars.db")


# Other settings
REQUEST_FINGERPRINTER_IMPLEMENTATION = "2.7"
TWISTED_REACTOR = "twisted.internet.asyncioreactor.AsyncioSelectorReactor"
FEED_EXPORT_ENCODING = "utf-8"

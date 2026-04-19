import json
import logging
import re

import scrapy

from bmw_scraper.items import BmwScraperItem

logger = logging.getLogger(__name__)

BASE = "https://usedcars.bmw.co.uk"
LIST_URL = BASE + "/vehicle/api/list/?payment_type=cash&size=23&page={page}"
DETAIL_URL = BASE + "/vehicle/api/?advert_id={advert_id}"
START_URL = BASE + "/result/?payment_type=cash&size=23&source=home"

JSON_HEADERS = {
    "Accept": "application/json, text/plain, */*",
    "X-Requested-With": "XMLHttpRequest",
}


class BmwSpider(scrapy.Spider):
    name = "bmw"
    max_pages = 5

    async def start(self):
        yield scrapy.Request(
            START_URL,
            callback=self._bootstrap,
            dont_filter=True,
        )

    def _bootstrap(self, response):
        csrf = self._extract_csrf(response)
        if not csrf:
            logger.warning("csrftoken not found")

        for page in range(1, self.max_pages + 1):
            url = LIST_URL.format(page=page)
            yield scrapy.Request(
                url,
                callback=self._parse_list,
                headers={**JSON_HEADERS, "X-CSRFToken": csrf},
                cb_kwargs={"csrf": csrf, "page": page},
                dont_filter=True,
            )


    def _parse_list(self, response, csrf, page):
        # Parsing cars list from the page
        try:
            data = json.loads(response.text)
        except json.JSONDecodeError:
            logger.error("Page %s - invalid response (status %s)", page, response.status)
            return

        results = data.get("results", [])
        logger.info("Page %s: received %s vehicles", page, len(results))

        for vehicle in results:
            advert_id = vehicle.get("advert_id")
            if not advert_id:
                continue
            yield scrapy.Request(
                DETAIL_URL.format(advert_id=advert_id),
                callback=self._parse_detail,
                headers={**JSON_HEADERS, "X-CSRFToken": csrf},
                cb_kwargs={"advert_id": advert_id},
            )

    def _parse_detail(self, response, advert_id):
        # Parsing car details by advert id
        try:
            payload = json.loads(response.text)
        except json.JSONDecodeError:
            logger.error("Сar #%s - invalid response", advert_id)
            return

        if not payload.get("success"):
            logger.warning("Сar #%s failed - skipping", advert_id)
            return

        v = payload.get("vehicle", {})

        spec = v.get("specification", {})
        engine = v.get("engine", {})
        battery = v.get("battery", {})
        colour = v.get("colour", {})
        dates = v.get("dates", {})
        ident = v.get("identification", {})
        cond = v.get("condition_and_state", {})

        item = BmwScraperItem(
            model=v.get("title"),
            name=spec.get("derivative"),
            mileage=cond.get("mileage"),         
            registered=dates.get("registration"), 
            engine=self._format_engine(engine),
            range=self._format_range(battery),
            exterior=colour.get("manufacturer_colour"),
            fuel=spec.get("raw_fuel_type"),
            transmission=spec.get("transmission"),
            registration=ident.get("registration"),
            upholstery=spec.get("interior")
        )

        yield item

    @staticmethod
    def _extract_csrf(response):
        # Extracting csrf from set-cookie
        for header in response.headers.getlist("Set-Cookie"):
            cookie_str = header.decode("utf-8", errors="replace")
            match = re.search(r"csrftoken=([^;]+)", cookie_str)
            if match:
                return match.group(1)
        return ""

    @staticmethod
    def _format_engine(engine: dict):
        # Engine in cubic centimeters
        size = engine.get("size", {})
        cc = size.get("cc") if isinstance(size, dict) else None
        if cc and int(cc) > 0:
            return f"{int(cc)} cc"
        return None

    @staticmethod
    def _format_range(battery: dict):
        # None for not electric cars
        range = battery.get("range", {}) if battery else {}
        value = range.get("value")
        unit = range.get("unit")
        if value and unit:
            return f"{value} {unit}"
        return None



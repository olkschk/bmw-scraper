# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


import logging
import sqlite3

from itemadapter import ItemAdapter
from scrapy.exceptions import DropItem

logger = logging.getLogger(__name__)


REQUIRED_FIELDS = ("model", "name", "registration")

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS cars (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    model           TEXT NOT NULL,
    name            TEXT NOT NULL,
    mileage         INTEGER,
    registered      TEXT,
    engine          TEXT,
    range           TEXT,
    exterior        TEXT,
    fuel            TEXT,
    transmission    TEXT,
    registration    TEXT UNIQUE NOT NULL,
    upholstery      TEXT
);
"""

INSERT_SQL = """
INSERT OR IGNORE INTO cars
    (model, name, mileage, registered, engine, range,
     exterior, fuel, transmission, registration, upholstery)
VALUES
    (:model, :name, :mileage, :registered, :engine, :range,
     :exterior, :fuel, :transmission, :registration, :upholstery);
"""

class ValidationPipeline:
    def process_item(self, item, **kwargs):
        adapter = ItemAdapter(item)

        for field in REQUIRED_FIELDS:
            if not adapter.get(field):
                raise DropItem(
                    f"Missing required {field} field | Dropping item {adapter}"
                )
            
        milleage = adapter.get("milleage")
        if milleage:
            try:
                cleaned_milleage = int(str(milleage).replace(",","").strip())
                adapter["milleage"] = cleaned_milleage
            except ValueError:
                logger.warning(
                    "Could not clean mileage '%s'. Setting NONE", milleage
                )
                adapter["mileage"] = None
        
        fuel = adapter.get("fuel")
        if fuel:
            try:
                cleaned_fuel = str(fuel).strip().lower()
                adapter["fuel"] = cleaned_fuel
            except ValueError:
                logger.warning(
                    "Could not clean fuel details '%s'. Setting NONE", fuel
                )
                adapter["fuel"] = None

        return item
    
class SQLitePipeline:
    def __init__(self, db_path: str):
        self.db_path = db_path

    @classmethod
    def from_crawler(cls, crawler):
        return cls(db_path=crawler.settings.get("SQLITE_DB_PATH", "bmw_cars.db"))

    def open_spider(self, **kwargs):
        self.conn = sqlite3.connect(self.db_path)
        self.conn.execute(CREATE_TABLE_SQL)
        self.conn.commit()
        logger.info("SQLite database opened")

    def close_spider(self, **kwargs):
        self.conn.commit()
        self.conn.close()
        logger.info("SQLite database closed.")

    def process_item(self, item, **kwargs):
        adapter = ItemAdapter(item)
        row = {
            field: adapter.get(field)
            for field in (
                "model", "name", "mileage", "registered", "engine", "range",
                "exterior", "fuel", "transmission", "registration", "upholstery",
            )
        }
        self.conn.execute(INSERT_SQL, row)
        self.conn.commit()
        logger.debug("Saved car: %s | reg: %s", row["model"], row["registration"])
        return item

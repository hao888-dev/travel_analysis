"""
========================================================================
 File       : scrape.py
 Bước       : Chạy bước 1
 Chức năng  : Lối tắt để chạy scraper: gọi src.scraper.main()
 Đầu vào    : data/html/*.html
 Đầu ra     : data/hotels_raw.csv
 Dùng chung : src/scraper.py
 Thư viện   : (chỉ dùng src/scraper.py)
 Cách chạy  : python scrape.py
========================================================================
"""
from src.scraper import main

if __name__ == "__main__":
    main()

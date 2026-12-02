"""
========================================================================
 File       : src/collect.py
 Bước       : 2/7 - Đọc dữ liệu thô
 Chức năng  : Đọc file CSV thô thành DataFrame
 Đầu vào    : data/hotels_raw.csv <- scraper.main()
 Đầu ra     : DataFrame thô -> clean.clean_data()
 Dùng chung : config.RAW_CSV
 Thư viện   : pandas
========================================================================
"""
import pandas as pd

from src.config import RAW_CSV


def load_raw_data(path=RAW_CSV) -> pd.DataFrame:
    """Đọc file CSV và trả về DataFrame.

    - "utf-8-sig": đọc được cả file CSV UTF-8 do Excel xuất ra (có ký tự ẩn BOM ở đầu file).
    - dtype=str: đọc mọi cột dưới dạng chữ. Nếu để pandas tự đoán, "1.041" bị hiểu
      thành số thực 1.041 và "334" thành 334.0, gây sai khi làm sạch. Việc đổi sang số
      do clean.py đảm nhận.
    """
    return pd.read_csv(path, encoding="utf-8-sig", dtype=str)

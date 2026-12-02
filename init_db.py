"""
========================================================================
 File       : init_db.py
 Bước       : Chạy pipeline bước 2 -> 4
 Chức năng  : Đọc CSV thô -> làm sạch -> lưu data/hotels_clean.csv -> nạp SQLite
 Đầu vào    : data/hotels_raw.csv <- scraper.main()
 Đầu ra     : data/hotels_clean.csv, data/travel.db
 Dùng chung : collect, clean, database
 Thư viện   : (chỉ dùng các module trong src/)
 Cách chạy  : python init_db.py   (chạy SAU python scrape.py)
========================================================================
"""
from src.clean import clean_data
from src.collect import load_raw_data
from src.config import CLEAN_CSV, RAW_CSV
from src.database import TravelDB


def main():
    if not RAW_CSV.exists():
        print("Chưa có file data/hotels_raw.csv.")
        print("Hãy lưu trang Agoda vào data/html/ rồi chạy: python scrape.py")
        return

    raw = load_raw_data()
    print(f"[1] Đọc dữ liệu thô: {len(raw)} dòng")

    clean = clean_data(raw)
    print(f"[2] Sau khi làm sạch: {len(clean)} dòng "
          f"(đã loại {len(raw) - len(clean)} dòng trùng/lỗi)")

    clean.to_csv(CLEAN_CSV, index=False, encoding="utf-8")
    print(f"[3] Đã lưu file sạch: {CLEAN_CSV.name}")

    db = TravelDB()
    db.import_dataframe(clean)
    print(f"[4] Đã nạp {len(db.get_all())} bản ghi vào SQLite")


if __name__ == "__main__":
    main()

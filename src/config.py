"""
========================================================================
 File       : src/config.py
 Bước       : Cấu hình chung
 Chức năng  : Đường dẫn file và các danh mục cố định (thành phố, loại hình,
              vùng miền). Mọi file khác đọc cấu hình từ đây
 Đầu vào    : (không)
 Đầu ra     : Hằng số dùng bởi scraper, collect, clean, database, app
 Dùng chung : (không)
 Thư viện   : pathlib
========================================================================
"""
from pathlib import Path

# Thư mục gốc của dự án (thư mục chứa app.py)
BASE_DIR = Path(__file__).resolve().parent.parent

RAW_CSV = BASE_DIR / "data" / "hotels_raw.csv"
CLEAN_CSV = BASE_DIR / "data" / "hotels_clean.csv"
DB_PATH = BASE_DIR / "data" / "travel.db"

CITIES = ["Hà Nội", "TP. Hồ Chí Minh", "Đà Nẵng", "Hội An", "Nha Trang",
          "Đà Lạt", "Phú Quốc", "Hạ Long", "Sa Pa", "Huế"]
ACCOMMODATION_TYPES = ["Khách sạn", "Resort", "Homestay", "Nhà nghỉ", "Căn hộ"]
REGIONS = ["Miền Bắc", "Miền Trung", "Tây Nguyên", "Miền Nam"]

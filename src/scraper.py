"""
========================================================================
 File       : src/scraper.py
 Bước       : 1/7 - Cào dữ liệu từ Agoda
 Chức năng  : Đọc các trang Agoda đã lưu (data/html/*.html), trích xuất thông tin
              từng chỗ ở và ghi ra data/hotels_raw.csv
 Đầu vào    : Các file HTML do người dùng lưu bằng trình duyệt (Ctrl + S)
 Đầu ra     : data/hotels_raw.csv -> collect.load_raw_data()
 Dùng chung : config.BASE_DIR, config.RAW_CSV
 Thư viện   : bs4 (BeautifulSoup), re, csv, pathlib, datetime
 Cách chạy  : python scrape.py
========================================================================

Chương trình chỉ đọc file HTML trên máy, không gửi yêu cầu nào tới Agoda.
Cách dùng:
    1. Mở Agoda, tìm một thành phố, CUỘN XUỐNG CUỐI TRANG để tải đủ khách sạn,
       rồi bấm Ctrl + S để lưu trang vào thư mục data/html/
    2. Lặp lại với các thành phố khác
    3. Chạy: python scrape.py  -> sau đó chạy: python init_db.py
"""
import csv
import re
from datetime import datetime
from pathlib import Path

from bs4 import BeautifulSoup

from src.config import BASE_DIR, RAW_CSV

# ===================== CẤU HÌNH =====================
INPUT_DIR = BASE_DIR / "data" / "html"   # thư mục chứa các trang Agoda đã lưu
OUTPUT_FILE = RAW_CSV                     # data/hotels_raw.csv (collect.py đọc file này)
PER_CITY = None      # mỗi thành phố lấy tối đa bao nhiêu chỗ ở (None = lấy hết)
LIMIT = None         # tổng số chỗ ở tối đa (None = không giới hạn)
COLLECTED_DATE = "03/12/2026"

COLUMNS = ["ten_cho_o", "thanh_pho", "vung_mien", "loai_hinh", "so_sao", "gia_phong",
           "diem_danh_gia", "so_luot_danh_gia", "ngay_cap_nhat", "hinh_anh"]

# Tên thành phố trên Agoda -> tên dùng trong app
CITY_NAMES = {"Hồ Chí Minh": "TP. Hồ Chí Minh", "Sapa": "Sa Pa", "Thừa Thiên Huế": "Huế",
              "Đảo Phú Quốc": "Phú Quốc"}

REGIONS = {
    "Hà Nội": "Miền Bắc", "Hạ Long": "Miền Bắc", "Sa Pa": "Miền Bắc", "Ninh Bình": "Miền Bắc",
    "Huế": "Miền Trung", "Đà Nẵng": "Miền Trung", "Hội An": "Miền Trung",
    "Nha Trang": "Miền Trung", "Quy Nhơn": "Miền Trung",
    "Đà Lạt": "Tây Nguyên", "Buôn Ma Thuột": "Tây Nguyên",
    "TP. Hồ Chí Minh": "Miền Nam", "Phú Quốc": "Miền Nam",
    "Vũng Tàu": "Miền Nam", "Cần Thơ": "Miền Nam",
}

# Từ khoá để nhận biết loại hình (xét theo thứ tự, gặp từ nào trước thì chọn loại đó)
TYPE_KEYWORDS = [
    ("Resort", ["resort", "khu nghỉ dưỡng"]),
    ("Căn hộ", ["căn hộ", "apartment", "residence", "condotel"]),
    ("Homestay", ["homestay", "nhà dân", "villa", "biệt thự"]),
    ("Nhà nghỉ", ["nhà nghỉ", "nhà khách", "hostel", "guesthouse", "motel", "lodge", "giường và bữa sáng"]),
]


# ===================== HÀM PHỤ =====================
def text_of(card, selector: str) -> str | None:
    """Lấy chữ bên trong phần tử đầu tiên khớp với CSS selector."""
    element = card.select_one(selector)
    return element.get_text(" ", strip=True) if element else None


def detect_type(type_text: str, name: str) -> str:
    """Xác định loại hình. Ưu tiên nhãn của Agoda (vd "Căn hộ dịch vụ");
    chỉ khi Agoda không ghi nhãn mới đoán theo tên chỗ ở."""
    text = (type_text or name).lower()
    for kind, keywords in TYPE_KEYWORDS:
        if any(word in text for word in keywords):
            return kind
    return "Khách sạn"


def detect_city(address: str) -> str:
    """ "Quận 1, Hồ Chí Minh - cách trung tâm 3 km"  ->  "TP. Hồ Chí Minh" """
    city = address.split(" - ")[0].split(",")[-1].strip()
    return CITY_NAMES.get(city, city)


# ===================== HÀM CHÍNH =====================
def parse_card(card, saved_date: str) -> dict | None:
    """Đọc 1 thẻ khách sạn. Trả về None nếu thẻ chưa tải xong hoặc không có giá."""
    name = text_of(card, '[data-selenium="hotel-name"]')
    price = text_of(card, '[data-selenium="display-price"]')
    if not name or not price:
        return None

    # Hạng sao và loại hình, ví dụ: "3 sao trên 5 3 sao Căn hộ dịch vụ"
    star_text = text_of(card, '[data-element-name="ssr-property-card-star-rating"]') or ""
    stars = re.search(r"([\d.]+) sao trên 5", star_text)
    # Nhãn loại hình nằm sau "N sao trên 5", vd "3 sao trên 5 3 sao Căn hộ dịch vụ" -> "Căn hộ dịch vụ";
    # chỉ có "4 sao trên 5" (không có nhãn) -> "" để đoán theo tên chỗ ở
    after = star_text.split("sao trên 5", 1)[1] if "sao trên 5" in star_text else ""
    type_text = re.sub(r"^\s*[\d.]+ sao\s*", "", after).strip()

    # Điểm và số lượt đánh giá, ví dụ: "Xếp hạng trung bình Tuyệt vời 8,5/10 với 6.783 bài đánh giá"
    review = card.find(attrs={"aria-label": re.compile(r"/10 với")})
    rating = reviews = None
    if review:
        match = re.search(r"([\d,]+)/10 với ([\d.]+)", review["aria-label"])
        if match:
            rating, reviews = match.group(1), match.group(2)

    city = detect_city(text_of(card, '[data-selenium="area-city-text"]') or "")
    image = next((img["src"] for img in card.find_all("img", src=True)
                  if "hotelImages" in img["src"]), None)

    return {
        "ten_cho_o": name,
        "thanh_pho": city,
        "vung_mien": REGIONS.get(city, "Khác"),
        "loai_hinh": detect_type(type_text, name),
        "so_sao": stars.group(1) if stars else None,
        "gia_phong": price,             # giữ nguyên dạng "1.526.686", app chính sẽ làm sạch
        "diem_danh_gia": rating,        # dạng "8,5"
        "so_luot_danh_gia": reviews,    # dạng "6.783"
        "ngay_cap_nhat": saved_date,
        "hinh_anh": image,
    }


def parse_file(path: Path) -> list[dict]:
    """Đọc toàn bộ thẻ khách sạn trong 1 file HTML đã lưu."""
    html = path.read_text(encoding="utf-8", errors="ignore")
    soup = BeautifulSoup(html, "html.parser")
    saved_date = COLLECTED_DATE or datetime.fromtimestamp(path.stat().st_mtime).strftime("%d/%m/%Y")

    cards = soup.select('li[data-selenium="hotel-item"]')
    rows = [row for row in (parse_card(card, saved_date) for card in cards) if row]
    print(f"  {path.name}: {len(cards)} thẻ, lấy được {len(rows)} chỗ ở")
    return rows


def pick_per_city(rows: list[dict]) -> list[dict]:
    """Mỗi thành phố giữ tối đa PER_CITY chỗ ở, rồi cắt tổng số còn LIMIT.

    Khi cắt tổng, lấy xoay vòng từng thành phố (mỗi nơi 1 chỗ, lặp lại)
    để không thành phố nào bị bỏ hẳn.
    """
    if not rows:
        return []
    by_city = {}                                   # {"Đà Lạt": [chỗ ở 1, chỗ ở 2, ...], ...}
    for row in rows:
        by_city.setdefault(row["thanh_pho"], []).append(row)
    if PER_CITY:
        by_city = {city: items[:PER_CITY] for city, items in by_city.items()}

    result = []
    for i in range(max(len(items) for items in by_city.values())):
        for items in by_city.values():
            if i < len(items):
                result.append(items[i])
    if LIMIT:
        result = result[:LIMIT]

    print("Số chỗ ở theo thành phố:")
    for city in by_city:
        print(f"  {city}: {sum(r['thanh_pho'] == city for r in result)}")
    return result


def main():
    files = sorted(f for f in INPUT_DIR.glob("*") if f.suffix.lower() in (".html", ".htm", ".txt"))
    if not files:
        print(f"Không thấy file HTML nào trong thư mục {INPUT_DIR}")
        return

    print(f"Đang đọc {len(files)} file...")
    all_rows, seen = [], set()
    for path in files:
        for row in parse_file(path):
            key = (row["ten_cho_o"], row["thanh_pho"])    # bỏ chỗ ở trùng giữa các file
            if key not in seen:
                seen.add(key)
                all_rows.append(row)

    all_rows = pick_per_city(all_rows)

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(all_rows)

    print(f"Đã lưu {len(all_rows)} chỗ ở vào {OUTPUT_FILE.name}")
    if LIMIT and len(all_rows) < LIMIT:
        print(f"Chưa đủ {LIMIT}: hãy lưu thêm trang (nhớ cuộn hết trang trước khi lưu).")


if __name__ == "__main__":
    main()

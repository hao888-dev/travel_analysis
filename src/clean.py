"""
========================================================================
 File       : src/clean.py
 Bước       : 3/7 - Làm sạch dữ liệu
 Chức năng  : Chuẩn hoá chuỗi, đổi giá/điểm/ngày sang đúng kiểu, xoá trùng,
              điền giá trị thiếu
 Đầu vào    : DataFrame thô <- collect.load_raw_data()
 Đầu ra     : DataFrame sạch -> database.TravelDB.import_dataframe()
 Dùng chung : config.CITIES
 Thư viện   : re, pandas
========================================================================
"""
import re

import pandas as pd

from src.config import CITIES


def parse_price(text) -> int | None:
    """Chuyển giá dạng chuỗi về số nguyên.

    Ví dụ: "1.250.000 VND" -> 1250000, "1,250,000đ" -> 1250000, "1250000" -> 1250000
    Cách làm: dùng regex xoá mọi ký tự không phải chữ số.
    """
    if pd.isna(text):
        return None
    digits = re.sub(r"\D", "", str(text))  # \D = ký tự không phải số
    return int(digits) if digits else None


def normalize_city(name: str) -> str:
    """Chuẩn hoá tên thành phố: bỏ khoảng trắng thừa, sửa viết hoa.

    " HÀ NỘI " -> "Hà Nội" (so khớp không phân biệt hoa thường với danh sách chuẩn)
    """
    cleaned = str(name).strip().lower()
    for standard_name in CITIES:
        if standard_name.lower() == cleaned:
            return standard_name
    return str(name).strip().title()


REQUIRED_COLUMNS = ["ten_cho_o", "thanh_pho", "vung_mien", "loai_hinh", "so_sao",
                    "gia_phong", "diem_danh_gia", "so_luot_danh_gia", "ngay_cap_nhat"]


def parse_number(text) -> float | None:
    """Đọc số thập phân, chấp nhận cả dấu phẩy kiểu Việt Nam: "8,7" -> 8.7"""
    if pd.isna(text):
        return None
    match = re.search(r"\d+([.,]\d+)?", str(text))
    return float(match.group().replace(",", ".")) if match else None


def clean_image_url(text) -> str | None:
    """Chỉ giữ link ảnh hợp lệ (bắt đầu bằng http:// hoặc https://)."""
    if pd.isna(text):
        return None
    url = str(text).strip()
    if url.startswith("//"):          # link dạng "//cdn..." -> thêm https:
        url = "https:" + url
    return url if re.match(r"^https?://", url) else None


def check_columns(df: pd.DataFrame):
    """Báo lỗi rõ ràng nếu file CSV thiếu cột bắt buộc."""
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"File CSV thiếu cột: {', '.join(missing)}")


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Làm sạch toàn bộ bảng dữ liệu, trả về bảng mới."""
    df = df.copy()
    df.columns = df.columns.str.strip()  # bỏ khoảng trắng thừa ở tên cột
    check_columns(df)

    # 1. Xoá dòng trống và dòng trùng lặp
    df = df.dropna(subset=["ten_cho_o", "thanh_pho"])
    df = df.drop_duplicates()

    # 2. Chuẩn hoá chuỗi
    df["ten_cho_o"] = df["ten_cho_o"].astype(str).str.strip()
    df["thanh_pho"] = df["thanh_pho"].apply(normalize_city)
    for col in ["vung_mien", "loai_hinh"]:
        df[col] = df[col].astype(str).str.strip()

    # 3. Chuyển giá và số lượt đánh giá từ chuỗi sang số nguyên
    df["gia_phong"] = df["gia_phong"].apply(parse_price)
    df = df.dropna(subset=["gia_phong"])  # không có giá thì không phân tích được
    df["gia_phong"] = df["gia_phong"].astype(int)
    df["so_luot_danh_gia"] = df["so_luot_danh_gia"].apply(parse_price).fillna(0).astype(int)

    # 4. Số sao ("4", "4 sao", "3.5") -> số nguyên, làm tròn xuống (3.5 sao -> 3 sao).
    #    Chỗ ở không xếp hạng (homestay...) để trống
    df["so_sao"] = (df["so_sao"].apply(parse_number) // 1).astype("Int64")

    # 5. Điểm đánh giá ("8.7" hoặc "8,7") -> số thực.
    #    Ô bị thiếu -> điền trung bình cùng thành phố; nếu cả thành phố đều thiếu -> trung bình chung
    df["diem_danh_gia"] = df["diem_danh_gia"].apply(parse_number)
    df["diem_danh_gia"] = df.groupby("thanh_pho")["diem_danh_gia"].transform(
        lambda s: s.fillna(s.mean())
    )
    df["diem_danh_gia"] = df["diem_danh_gia"].fillna(df["diem_danh_gia"].mean()).round(1)

    # 6. Ngày tháng: đọc theo kiểu Việt Nam (ngày trước, tháng sau), lưu lại dạng yyyy-mm-dd.
    #    Ngày không đọc được -> để trống thay vì làm dừng chương trình
    dates = pd.to_datetime(df["ngay_cap_nhat"], format="mixed", dayfirst=True, errors="coerce")
    df["ngay_cap_nhat"] = dates.dt.strftime("%Y-%m-%d")

    # 7. Link ảnh (cột không bắt buộc): file không có cột này -> để trống
    if "hinh_anh" not in df.columns:
        df["hinh_anh"] = None
    df["hinh_anh"] = df["hinh_anh"].apply(clean_image_url)

    return df.reset_index(drop=True)

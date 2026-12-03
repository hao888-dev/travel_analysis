"""
========================================================================
 File       : src/database.py
 Bước       : 4/7 - Cơ sở dữ liệu
 Chức năng  : Lớp TravelDB quản lý bảng cho_o trong SQLite:
              Thêm, Xem, Sửa, Xoá, Tìm kiếm/Lọc
 Đầu vào    : DataFrame sạch <- clean.clean_data()
 Đầu ra     : DataFrame / dict -> app.py
 Dùng chung : config.DB_PATH
 Thư viện   : sqlite3, pandas
========================================================================

Lược đồ bảng giống hệt file schema.sql. Sửa cột ở đây thì sửa cả schema.sql.
"""
import sqlite3

import pandas as pd

from src.config import DB_PATH

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS cho_o (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    ten_cho_o        TEXT    NOT NULL,
    thanh_pho        TEXT    NOT NULL,
    vung_mien        TEXT    NOT NULL,
    loai_hinh        TEXT    NOT NULL,
    so_sao           INTEGER CHECK (so_sao BETWEEN 1 AND 5),
    gia_phong        INTEGER NOT NULL CHECK (gia_phong > 0),
    diem_danh_gia    REAL    CHECK (diem_danh_gia BETWEEN 0 AND 10),
    so_luot_danh_gia INTEGER DEFAULT 0,
    ngay_cap_nhat    TEXT,
    hinh_anh         TEXT
);
"""

COLUMNS = ["ten_cho_o", "thanh_pho", "vung_mien", "loai_hinh", "so_sao",
           "gia_phong", "diem_danh_gia", "so_luot_danh_gia", "ngay_cap_nhat", "hinh_anh"]


class TravelDB:
    """Lớp quản lý bảng `cho_o` trong SQLite."""

    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self.create_table()

    def _connect(self):
        return sqlite3.connect(self.db_path)

    def create_table(self):
        with self._connect() as conn: # Tạo kết nối đến cơ sở dữ liệu SQLite và gán đối tượng kết nối cho biến `conn`
            conn.execute(CREATE_TABLE_SQL)
            # CSDL tạo từ bản cũ chưa có cột hinh_anh -> thêm cột này vào
            existing = [row[1] for row in conn.execute("PRAGMA table_info(cho_o)")] # Lấy danh sách tên các cột
            if "hinh_anh" not in existing:
                conn.execute("ALTER TABLE cho_o ADD COLUMN hinh_anh TEXT")

    # ---------- Nạp dữ liệu ban đầu ----------
    def import_dataframe(self, df: pd.DataFrame):
        """Xoá dữ liệu cũ và nạp toàn bộ DataFrame đã làm sạch vào bảng."""
        with self._connect() as conn:
            conn.execute("DELETE FROM cho_o")
            df[COLUMNS].to_sql("cho_o", conn, if_exists="append", index=False)

    # ---------- READ: Xem ----------
    def get_all(self) -> pd.DataFrame:
        with self._connect() as conn:
            return pd.read_sql("SELECT * FROM cho_o ORDER BY id", conn)

    def get_by_id(self, record_id: int) -> dict | None:
        with self._connect() as conn:
            conn.row_factory = sqlite3.Row
            row = conn.execute("SELECT * FROM cho_o WHERE id = ?", (record_id,)).fetchone()
            return dict(row) if row else None

    # ---------- CREATE: Thêm ----------
    def add(self, data: dict) -> int:
        placeholders = ", ".join("?" for _ in COLUMNS)
        sql = f"INSERT INTO cho_o ({', '.join(COLUMNS)}) VALUES ({placeholders})"
        with self._connect() as conn:
            cursor = conn.execute(sql, [data[c] for c in COLUMNS])
            return cursor.lastrowid

    # ---------- UPDATE: Sửa ----------
    def update(self, record_id: int, data: dict):
        set_clause = ", ".join(f"{c} = ?" for c in COLUMNS)
        sql = f"UPDATE cho_o SET {set_clause} WHERE id = ?"
        with self._connect() as conn:
            conn.execute(sql, [data[c] for c in COLUMNS] + [record_id])

    # ---------- DELETE: Xoá ----------
    def delete(self, record_id: int):
        with self._connect() as conn:
            conn.execute("DELETE FROM cho_o WHERE id = ?", (record_id,))

    # ---------- SEARCH: Tìm kiếm / Lọc ----------
    def search(self, keyword="", cities=None, types=None,
               price_range=None, min_rating=0.0) -> pd.DataFrame:
        """Tìm theo tên và lọc theo nhiều điều kiện.

        Câu SQL được ghép dần từng điều kiện; giá trị truyền qua dấu `?`
        để tránh lỗi SQL Injection.
        """
        sql = "SELECT * FROM cho_o WHERE diem_danh_gia >= ?"
        params = [min_rating]

        if keyword:
            sql += " AND ten_cho_o LIKE ?"
            params.append(f"%{keyword}%")
        if cities:
            sql += f" AND thanh_pho IN ({', '.join('?' for _ in cities)})"
            params.extend(cities)
        if types:
            sql += f" AND loai_hinh IN ({', '.join('?' for _ in types)})"
            params.extend(types)
        if price_range:
            sql += " AND gia_phong BETWEEN ? AND ?"
            params.extend(price_range)

        sql += " ORDER BY diem_danh_gia DESC"
        with self._connect() as conn:
            return pd.read_sql(sql, conn, params=params)

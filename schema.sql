-- Phải khớp với CREATE_TABLE_SQL trong src/database.py
-- Lược đồ CSDL SQLite của dự án (file: data/travel.db)
CREATE TABLE IF NOT EXISTS cho_o (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    ten_cho_o        TEXT    NOT NULL,                              -- Tên khách sạn/homestay
    thanh_pho        TEXT    NOT NULL,                              -- Thành phố
    vung_mien        TEXT    NOT NULL,                              -- Miền Bắc/Trung/Nam, Tây Nguyên
    loai_hinh        TEXT    NOT NULL,                              -- Khách sạn, Resort, Homestay...
    so_sao           INTEGER CHECK (so_sao BETWEEN 1 AND 5),        -- Hạng sao
    gia_phong        INTEGER NOT NULL CHECK (gia_phong > 0),        -- Giá/đêm (VNĐ)
    diem_danh_gia    REAL    CHECK (diem_danh_gia BETWEEN 0 AND 10),-- Điểm thang 10
    so_luot_danh_gia INTEGER DEFAULT 0,                             -- Số lượt đánh giá
    ngay_cap_nhat    TEXT,                                          -- yyyy-mm-dd
    hinh_anh         TEXT                                           -- Link ảnh (không bắt buộc)
);

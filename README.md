# Đồ án COMP1804 – Phân tích dữ liệu du lịch Việt Nam

Ứng dụng web giúp tra cứu, thống kê, so sánh chỗ ở (khách sạn, resort, homestay...) tại các điểm du lịch Việt Nam, và gợi ý chỗ ở phù hợp với ngân sách. Dữ liệu được thu thập từ Agoda.

## 1. Cài đặt và chạy

Dự án dùng **môi trường ảo (venv)** để chạy giống nhau trên mọi máy. Mở PowerShell **tại thư mục có file `app.py`**.

**Lần đầu trên mỗi máy** (chỉ làm 1 lần):

```powershell
py -m venv .venv                            # tạo môi trường ảo (máy không có lệnh py: python -m venv .venv)
.venv\Scripts\Activate.ps1                  # kích hoạt, đầu dòng lệnh hiện (.venv)
python -m pip install -r requirements.txt   # cài thư viện vào môi trường ảo
```

**Mỗi lần chạy:** kích hoạt môi trường ảo, rồi chạy lần lượt 3 lệnh theo đúng thứ tự:

```powershell
.venv\Scripts\Activate.ps1
python scrape.py                  # Bước 1: cào dữ liệu từ các trang Agoda trong data/html/
python init_db.py                 # Bước 2–4: đọc CSV -> làm sạch -> nạp vào SQLite
python -m streamlit run app.py    # Bước 5–7: mở ứng dụng tại http://localhost:8501
```

> - Nếu PowerShell báo *running scripts is disabled*, chạy 1 lần: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, rồi kích hoạt lại.
> - Có thể bỏ bước kích hoạt và gọi thẳng Python trong môi trường ảo, ví dụ: `.venv\Scripts\python -m streamlit run app.py`.
> - Trong VS Code: `Ctrl + Shift + P` → **Python: Select Interpreter** → chọn bản có `.venv`.
> - Thư mục `.venv` không đưa lên GitHub (đã khai báo trong `.gitignore`). Sau khi clone về, mỗi máy tự tạo môi trường ảo theo các bước trên.
> - macOS/Linux: dùng `python3 -m venv .venv` và `source .venv/bin/activate`.

### Chuẩn bị trang Agoda (trước khi chạy `scrape.py`)

1. Mở agoda.com, tìm một thành phố với **cùng ngày nhận phòng** cho mọi thành phố (1 đêm, 2 người lớn).
2. **Cuộn chậm xuống cuối trang** để Agoda tải đủ thông tin khách sạn.
3. Bấm **Ctrl + S**, lưu vào thư mục `data/html/`, đặt tên theo thành phố (ví dụ `da-lat.html`).
4. Lặp lại với các thành phố khác, mỗi thành phố 1 trang.

Số chỗ ở lấy về chỉnh ở 2 biến đầu file `src/scraper.py`: `PER_CITY` (mỗi thành phố tối đa) và `LIMIT` (tổng tối đa); đặt `None` để lấy toàn bộ.

> Chưa có dữ liệu thì app vẫn mở được và hiện hướng dẫn. Cũng có thể thêm chỗ ở thủ công ở trang **Quản lý dữ liệu**.

## 2. Thành viên và phân công

| Thành viên | MSSV | Phụ trách |
|---|---|---|
| Nguyễn Chí Hào (nhóm trưởng) | 50.01.104.043 | `app.py`: phần khung (cấu hình trang, CSS, các hàm dùng chung, điều hướng) và các trang Thống kê, So sánh điểm đến, Gợi ý điểm đến; `init_db.py` (chạy pipeline); `.streamlit/config.toml`; slide và viết báo cáo |
| Võ Hoàng Quân | 50.01.104.127 | `app.py`: trang Tra cứu và trang Quản lý dữ liệu (form thêm/sửa, xoá); `src/charts.py` (biểu đồ); `src/icons.py` (icon giao diện); demo web |
| Nguyễn Thanh Phong | 50.01.104.118 | `src/database.py` (CSDL, CRUD, tìm kiếm), `src/clean.py` (làm sạch dữ liệu), `schema.sql`; thuyết trình |
| Lê Nhật Trí | 50.01.104.167 | `src/scraper.py`, `scrape.py` (cào dữ liệu Agoda); thu thập dữ liệu thật |
| Nguyễn Đức Tính | 50.01.104.163 | `src/config.py` (cấu hình), `src/collect.py` (đọc dữ liệu), `src/analysis.py` (phân tích, xếp hạng điểm đến) |

## 3. Cấu trúc thư mục

```
├── scrape.py                 Chạy bước 1: cào dữ liệu
├── init_db.py                Chạy bước 2–4: CSV -> làm sạch -> SQLite
├── app.py                    Bước 7: giao diện Streamlit (5 trang)
├── schema.sql                Lược đồ CSDL
├── requirements.txt
├── .streamlit/config.toml    Màu sắc giao diện
├── data/
│   ├── html/                 Các trang Agoda đã lưu (Ctrl + S)
│   ├── hotels_raw.csv        (tự sinh bởi scrape.py)
│   ├── hotels_clean.csv      (tự sinh bởi init_db.py)
│   └── travel.db             (tự sinh bởi init_db.py)
└── src/
    ├── config.py             Đường dẫn, danh mục dùng chung
    ├── scraper.py            Bước 1: cào dữ liệu (BeautifulSoup)
    ├── collect.py            Bước 2: đọc CSV thô
    ├── clean.py              Bước 3: làm sạch (regex + pandas)
    ├── database.py           Bước 4: lớp TravelDB, CRUD + tìm kiếm
    ├── analysis.py           Bước 5: thống kê (pandas)
    ├── charts.py             Bước 6: biểu đồ (Matplotlib)
    └── icons.py              Icon SVG cho giao diện
```

## 4. Pipeline: luồng dữ liệu giữa các file

```
data/html/*.html
   │  scraper.main()                         Bước 1
   ▼
data/hotels_raw.csv
   │  collect.load_raw_data()                Bước 2
   ▼
DataFrame thô
   │  clean.clean_data()                     Bước 3
   ▼
DataFrame sạch
   │  TravelDB.import_dataframe()            Bước 4
   ▼
data/travel.db  ──  TravelDB.get_all() / search() / add() / update() / delete()
   │
   ├─ analysis.overview(), stats_by(),       Bước 5
   │  rank_destinations(), recommend()
   ├─ charts.bar_avg_price(), ...            Bước 6
   ▼
app.py (Streamlit)                           Bước 7
```

| Bước | File | Kỹ thuật chính |
|---|---|---|
| 1. Cào dữ liệu | `scraper.py` | BeautifulSoup, CSS selector, regex, ghi CSV |
| 2. Đọc dữ liệu | `collect.py` | `pd.read_csv` |
| 3. Làm sạch | `clean.py` | `re.sub`, `strip/lower`, `drop_duplicates`, `fillna`, `to_datetime` |
| 4. CSDL | `database.py` | `sqlite3`, SQL có tham số `?`, lớp `TravelDB` |
| 5. Phân tích | `analysis.py` | `groupby().agg()`, lọc DataFrame, `sort_values` nhiều cột |
| 6. Biểu đồ | `charts.py` | `barh`, `bar`, `pie`, `subplots` |
| 7. Giao diện | `app.py` | `st.navigation`, `st.form`, `st.tabs`, `st.dataframe` |

## 5. Quy ước chung của nhóm

Mọi người tuân theo các quy ước sau để code đồng bộ:

1. **Phần đầu file:** mọi file `.py` mở đầu bằng khung chú thích cùng mẫu dưới đây. Khi sửa chức năng, đầu vào hay đầu ra của file thì cập nhật khung này.
   ```
   ========================================================================
    File       : src/clean.py
    Bước       : 3/7 - Làm sạch dữ liệu
    Chức năng  : ...
    Đầu vào    : <nhận dữ liệu từ hàm nào>
    Đầu ra     : <trả dữ liệu cho hàm nào>
    Dùng chung : <hằng số lấy từ config.py>
    Thư viện   : <các thư viện file sử dụng>
   ========================================================================
   ```
2. **Tên cột thống nhất:** cả dự án dùng chung 10 tên cột tiếng Việt không dấu: `ten_cho_o, thanh_pho, vung_mien, loai_hinh, so_sao, gia_phong, diem_danh_gia, so_luot_danh_gia, ngay_cap_nhat, hinh_anh`. Đổi tên một cột thì phải báo cả nhóm, vì cột xuất hiện ở `scraper.py`, `clean.py`, `database.py`, `schema.sql` và `app.py`.
3. **Cấu hình chỉ đặt một chỗ:** đường dẫn file và danh mục (thành phố, loại hình, vùng miền) chỉ khai báo trong `src/config.py`. File khác cần thì `import` từ đây, không tự khai báo lại.
4. **Lược đồ CSDL khớp nhau:** `CREATE_TABLE_SQL` trong `database.py` và `schema.sql` phải giống nhau.
5. **Đặt tên:** biến và hàm dùng `snake_case` (`clean_data`, `gia_phong`), lớp dùng `PascalCase` (`TravelDB`), hằng số viết hoa (`RAW_CSV`).
6. **Chú thích:** mỗi hàm có docstring tiếng Việt mô tả việc hàm làm, kèm ví dụ nếu cần.

## 6. Chức năng

| Yêu cầu của đề | Trang trong app |
|---|---|
| Thống kê giá và điểm đánh giá, biểu đồ | **Thống kê** |
| Tìm kiếm, lọc | **Tra cứu** |
| So sánh địa điểm | **So sánh điểm đến** |
| Dashboard hỗ trợ chọn điểm đến | **Gợi ý điểm đến**: (1) *Nên đi đâu?* xếp hạng thành phố theo ngân sách và điểm mong muốn; (2) *Nên ở đâu?* gợi ý chỗ ở đáng tiền tại thành phố được chọn |
| CSDL: thêm, xem, sửa, xoá | **Quản lý dữ liệu** |

## 7. Dữ liệu

### 7.1. Nguồn dữ liệu

- **Nguồn:** Agoda.com. Nhóm lưu trang kết quả tìm kiếm đầu tiên của mỗi thành phố bằng trình duyệt, sau đó dùng chương trình Python (BeautifulSoup, `src/scraper.py`) trích xuất dữ liệu. Dữ liệu chỉ dùng cho mục đích học tập.
- **Thời gian thu thập:** 03/12/2026.
- **Điều kiện tra giá:** nhận phòng 09/12/2026, 2 người lớn; riêng Đà Lạt nhận phòng 11/12/2026, 1 người lớn. Giá là **giá mỗi đêm, chưa gồm thuế và phí**.
- **Quy mô:** 577 chỗ ở, 9 thành phố: Hà Nội (68), Hạ Long (87), Sa Pa (65), Huế (87), Đà Nẵng (59), Nha Trang (46), Đà Lạt (79), TP. Hồ Chí Minh (44), Phú Quốc (42).
- **Tệp nguồn:** các trang đã lưu nằm trong `data/html/`.

### 7.2. Cấu trúc file `data/hotels_raw.csv`

| Cột | Ý nghĩa | Ví dụ |
|---|---|---|
| `ten_cho_o` | Tên chỗ ở | `Dalat Palace` |
| `thanh_pho` | Thành phố | `Đà Lạt` |
| `vung_mien` | Vùng miền | `Tây Nguyên` |
| `loai_hinh` | Loại hình | `Khách sạn`, `Resort`, `Homestay`, `Nhà nghỉ`, `Căn hộ` |
| `so_sao` | Hạng sao, để trống nếu không xếp hạng | `4`, `3.5` |
| `gia_phong` | Giá 1 đêm (VNĐ) | `1.526.686` |
| `diem_danh_gia` | Điểm thang 10 | `8,5` |
| `so_luot_danh_gia` | Số lượt đánh giá | `6.783` |
| `ngay_cap_nhat` | Ngày lưu trang | `02/12/2026` |
| `hinh_anh` | Link ảnh, *không bắt buộc* | `//pix8.agoda.net/hotelImages/...` |

### 7.3. Các bước làm sạch (`clean.py`)

| Lỗi trong dữ liệu thô | Cách xử lý |
|---|---|
| Thiếu cột bắt buộc | Dừng và báo tên cột bị thiếu |
| Dòng trống, dòng trùng lặp | Xoá |
| Tên thành phố sai hoa/thường, thừa dấu cách | Chuẩn hoá về tên chuẩn |
| Giá ghi nhiều kiểu (`1.526.686`, `650,000đ`) | Dùng regex lấy phần số |
| Không có giá (ví dụ "Liên hệ") | Loại bỏ dòng |
| Điểm dùng dấu phẩy (`8,5`) | Đổi thành `8.5` |
| Hạng sao lẻ (`3.5`) | Làm tròn xuống (`3`) |
| Thiếu điểm đánh giá | Điền trung bình của cùng thành phố |
| Ngày nhiều định dạng | Đọc theo kiểu ngày/tháng/năm, lưu `yyyy-mm-dd` |
| Link ảnh dạng `//pix8...` hoặc không hợp lệ | Thêm `https:`, bỏ link sai |

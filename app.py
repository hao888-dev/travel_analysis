"""
========================================================================
 File       : app.py
 Bước       : 7/7 - Giao diện web
 Chức năng  : Ứng dụng Streamlit 5 trang: Thống kê, Tra cứu, So sánh điểm đến,
              Gợi ý điểm đến, Quản lý dữ liệu
 Đầu vào    : database.TravelDB, analysis, charts, icons
 Đầu ra     : Giao diện web tại http://localhost:8501
 Dùng chung : config.CITIES, ACCOMMODATION_TYPES, REGIONS
 Thư viện   : streamlit, pandas
 Cách chạy  : python -m streamlit run app.py
========================================================================

Giao diện màu sắc (theme) nằm ở .streamlit/config.toml.
"""
from datetime import date

import pandas as pd
import streamlit as st

import init_db
from src import analysis, charts
from src.config import ACCOMMODATION_TYPES, CITIES, REGIONS
from src.database import TravelDB
from src.icons import placeholder_image, svg

st.set_page_config(page_title="Du lịch Việt Nam", page_icon=":material/travel_explore:", layout="wide")

db = TravelDB()
if db.get_all().empty:  # CSDL trống: nếu đã có file CSV thì tự nạp vào
    init_db.main()

# Cách hiển thị các cột trong bảng: tên tiếng Việt + định dạng số
COLUMN_CONFIG = {
    "id": st.column_config.NumberColumn("ID", width="small"),
    "hinh_anh": st.column_config.ImageColumn("Ảnh", width="small"),
    "ten_cho_o": st.column_config.TextColumn("Tên chỗ ở", width="large"),
    "thanh_pho": "Thành phố",
    "vung_mien": "Vùng miền",
    "loai_hinh": "Loại hình",
    "so_sao": st.column_config.NumberColumn("Sao", format="%d sao"),
    "gia_phong": st.column_config.NumberColumn("Giá/đêm (đ)", format="localized"),
    "diem_danh_gia": st.column_config.ProgressColumn("Điểm", min_value=0, max_value=10, format="%.1f"),
    "so_luot_danh_gia": st.column_config.NumberColumn("Lượt đánh giá", format="localized"),
    "ngay_cap_nhat": "Cập nhật",
    "so_cho_o": "Số chỗ ở",
    "gia_tb": st.column_config.NumberColumn("Giá TB (đ)", format="localized"),
    "gia_thap_nhat": st.column_config.NumberColumn("Thấp nhất (đ)", format="localized"),
    "gia_cao_nhat": st.column_config.NumberColumn("Cao nhất (đ)", format="localized"),
    "diem_tb": st.column_config.NumberColumn("Điểm TB", format="%.2f"),
    "diem_dang_tien": st.column_config.NumberColumn("Điểm đáng tiền", format="%.2f"),
    "so_lua_chon": st.column_config.NumberColumn("Số chỗ ở phù hợp"),
    "hang": st.column_config.NumberColumn("Hạng", width="small"),
}


PLACEHOLDER = placeholder_image()


def image_of(url) -> str:
    """Trả về link ảnh; nếu chỗ ở chưa có ảnh thì dùng ảnh thay thế."""
    return url if isinstance(url, str) and url else PLACEHOLDER


def show_table(data: pd.DataFrame, **kwargs):
    """Hiển thị bảng với cấu hình cột chung. Cột ảnh (nếu có) được đưa lên đầu."""
    if "hinh_anh" in data.columns:
        data = data.copy()
        data["hinh_anh"] = data["hinh_anh"].apply(image_of)
        data = data[["hinh_anh"] + [c for c in data.columns if c != "hinh_anh"]]
    st.dataframe(data, column_config=COLUMN_CONFIG, width="stretch", **kwargs)


def options(df: pd.DataFrame, column: str, defaults: list) -> list:
    """Danh sách lựa chọn = danh mục mặc định + các giá trị mới có trong dữ liệu."""
    extra = sorted(set(df[column].dropna()) - set(defaults))
    return defaults + extra


def format_vnd(value) -> str:
    return f"{int(value):,} đ".replace(",", ".")


# CSS cho tiêu đề trang và thẻ chỉ số có icon SVG
st.markdown("""
<style>
.page-header {display: flex; align-items: center; gap: 14px; margin-bottom: 4px;}
.page-header .icon {background: #E3F1F2; color: #0E7C86; border-radius: 12px;
                    padding: 10px; display: flex;}
.page-header h1 {margin: 0; padding: 0; font-size: 2rem;}
.stat-card {display: flex; align-items: center; gap: 14px; padding: 16px 18px;
            border: 1px solid #DDE7E8; border-radius: 12px; background: #FFFFFF;}
.stat-card .icon {background: #E3F1F2; color: #0E7C86; border-radius: 10px;
                  padding: 9px; display: flex;}
.stat-card .label {font-size: 0.85rem; color: #6B7C85;}
.stat-card .value {font-size: 1.5rem; font-weight: 600; color: #1F2933;}
</style>
""", unsafe_allow_html=True)


def has_data(df: pd.DataFrame) -> bool:
    """Nếu CSDL chưa có dữ liệu thì hiện hướng dẫn và trả về False."""
    if not df.empty:
        return True
    st.info("**Chưa có dữ liệu.** Thực hiện lần lượt:\n"
            "1. Lưu các trang kết quả Agoda vào thư mục `data/html/`\n"
            "2. Chạy `python scrape.py`\n"
            "3. Chạy `python init_db.py`, rồi tải lại trang này\n\n"
            "Hoặc thêm chỗ ở thủ công ở trang **Quản lý dữ liệu**.",
            icon=":material/info:")
    return False


def page_header(icon: str, title: str, description: str):
    """Tiêu đề trang: icon SVG + tên trang + mô tả ngắn."""
    st.markdown(f'<div class="page-header"><div class="icon">{svg(icon, 28)}</div>'
                f'<h1>{title}</h1></div>', unsafe_allow_html=True)
    st.caption(description)
    st.divider()


def stat_card(container, icon: str, label: str, value):
    """Thẻ chỉ số: icon SVG bên trái, nhãn và giá trị bên phải."""
    container.markdown(f'<div class="stat-card"><div class="icon">{svg(icon, 22)}</div>'
                       f'<div><div class="label">{label}</div>'
                       f'<div class="value">{value}</div></div></div>',
                       unsafe_allow_html=True)


# ======================= TRANG 1: THỐNG KÊ =======================
def page_dashboard():
    page_header("chart", "Thống kê tổng quan", "Giá phòng và điểm đánh giá của các điểm đến du lịch.")
    df = db.get_all()
    if not has_data(df):
        return
    info = analysis.overview(df)

    cols = st.columns(4)
    stat_card(cols[0], "hotel", "Tổng số chỗ ở", info["so_cho_o"])
    stat_card(cols[1], "pin", "Số thành phố", info["so_thanh_pho"])
    stat_card(cols[2], "money", "Giá trung bình/đêm", format_vnd(info["gia_trung_binh"]))
    stat_card(cols[3], "star", "Điểm trung bình", f"{info['diem_trung_binh']} / 10")
    st.write("")

    city_stats = analysis.stats_by(df, "thanh_pho")
    left, right = st.columns(2)
    with left.container(border=True):
        st.pyplot(charts.bar_avg_price(city_stats))
    with right.container(border=True):
        st.pyplot(charts.bar_avg_rating(city_stats))

    left, right = st.columns([1, 2])
    with left.container(border=True):
        st.pyplot(charts.pie_type_share(df))
    with right.container(border=True):
        st.subheader("Thống kê theo loại hình")
        show_table(analysis.stats_by(df, "loai_hinh"))

    st.subheader("Thống kê theo thành phố")
    show_table(city_stats)


# ======================= TRANG 2: TRA CỨU =======================
def page_search():
    page_header("search", "Tra cứu chỗ ở", "Tìm theo tên và lọc theo thành phố, loại hình, giá, điểm đánh giá.")
    df = db.get_all()
    if not has_data(df):
        return

    with st.container(border=True):
        keyword = st.text_input("Tên chỗ ở", placeholder="Ví dụ: Hotel, Resort, Lotus...")
        c1, c2 = st.columns(2)
        cities = c1.multiselect("Thành phố", sorted(df["thanh_pho"].unique()), placeholder="Tất cả")
        types = c2.multiselect("Loại hình", sorted(df["loai_hinh"].unique()), placeholder="Tất cả")
        c3, c4 = st.columns(2)
        max_price = int(df["gia_phong"].max())
        price_range = c3.slider("Khoảng giá (đ/đêm)", 0, max_price, (0, max_price), step=50_000)
        min_rating = c4.slider("Điểm tối thiểu", 0.0, 10.0, 0.0, step=0.5)

    result = db.search(keyword, cities, types, price_range, min_rating)
    st.markdown(f"**Tìm thấy {len(result)} kết quả**")
    show_table(result, hide_index=True)


# ======================= TRANG 3: SO SÁNH =======================
def page_compare():
    page_header("compare", "So sánh điểm đến", "Chọn 2–4 thành phố để so sánh giá và điểm đánh giá.")
    df = db.get_all()
    if not has_data(df):
        return
    city_stats = analysis.stats_by(df, "thanh_pho")
    selected = st.multiselect("Thành phố", list(city_stats.index),
                              default=list(city_stats.index[:3]), max_selections=4)
    if len(selected) < 2:
        st.info("Hãy chọn ít nhất 2 thành phố để so sánh.")
        return

    with st.container(border=True):
        st.pyplot(charts.compare_cities(city_stats, selected))
    show_table(city_stats.loc[selected])

    cheapest = city_stats.loc[selected, "gia_tb"].idxmin()
    best = city_stats.loc[selected, "diem_tb"].idxmax()
    c1, c2 = st.columns(2)
    c1.success(f"Giá trung bình rẻ nhất: **{cheapest}**", icon=":material/savings:")
    c2.success(f"Điểm đánh giá cao nhất: **{best}**", icon=":material/grade:")


# ======================= TRANG 4: GỢI Ý =======================
def page_recommend():
    page_header("bulb", "Gợi ý điểm đến và chỗ ở",
                "Nhập ngân sách và điểm đánh giá mong muốn: hệ thống gợi ý nên đi thành phố nào, "
                "rồi nên ở đâu tại thành phố đó.")
    df = db.get_all()
    if not has_data(df):
        return

    with st.container(border=True):
        c1, c2 = st.columns(2)
        budget = c1.number_input("Ngân sách tối đa/đêm (đ)", 100_000, 20_000_000, 1_000_000, step=100_000)
        min_rating = c2.slider("Điểm tối thiểu", 5.0, 10.0, 8.0, step=0.1)

    # ---------- Phần 1: Nên đi đâu? (xếp hạng điểm đến) ----------
    st.subheader("1. Nên đi đâu?")
    ranking = analysis.rank_destinations(df, budget, min_rating)
    if ranking.empty:
        st.warning("Không thành phố nào có chỗ ở phù hợp. Hãy tăng ngân sách hoặc giảm điểm tối thiểu.")
        return

    best_city = ranking.index[0]
    top = ranking.iloc[0]
    st.success(f"Với ngân sách **{format_vnd(budget)}/đêm** và điểm từ **{min_rating}** trở lên, "
               f"**{best_city}** là điểm đến phù hợp nhất: có {int(top['so_lua_chon'])} chỗ ở phù hợp, "
               f"điểm trung bình {top['diem_tb']}.", icon=":material/travel_explore:")
    c1, c2, c3 = st.columns(3)
    stat_card(c1, "pin", "Điểm đến đề xuất", best_city)
    stat_card(c2, "hotel", "Số chỗ ở phù hợp", int(top["so_lua_chon"]))
    stat_card(c3, "money", "Giá trung bình", format_vnd(top["gia_tb"]))
    st.write("")
    table = ranking.reset_index()
    table.insert(0, "hang", range(1, len(table) + 1))  # cột thứ hạng 1, 2, 3...
    show_table(table, hide_index=True)

    # ---------- Phần 2: Nên ở đâu? (gợi ý chỗ ở) ----------
    st.subheader("2. Nên ở đâu?")
    st.caption("Chỗ ở đáng tiền nhất (điểm đáng tiền = điểm đánh giá ÷ giá theo triệu đồng).")
    city_options = list(ranking.index) + ["Tất cả"]
    city = st.selectbox("Thành phố", city_options, index=0)  # mặc định: điểm đến đề xuất

    data = df if city == "Tất cả" else df[df["thanh_pho"] == city]
    result = analysis.recommend(data, budget, min_rating)

    best = result.iloc[0]
    with st.container(border=True):
        left, right = st.columns([2, 3], gap="large")
        left.image(image_of(best["hinh_anh"]), width="stretch")
        with right:
            st.markdown(f'<div class="page-header" style="color:#0E7C86">{svg("trophy", 22)}'
                        f'<b>LỰA CHỌN TỐT NHẤT</b></div>', unsafe_allow_html=True)
            st.markdown(f"### {best['ten_cho_o']}")
            st.caption(f"{best['loai_hinh']} · {best['thanh_pho']}")
            stat_card(st, "money", "Giá/đêm", format_vnd(best["gia_phong"]))
            st.write("")
            stat_card(st, "star", "Điểm đánh giá", f"{best['diem_danh_gia']} / 10")

    show_table(result[["hinh_anh", "ten_cho_o", "thanh_pho", "loai_hinh", "gia_phong",
                       "diem_danh_gia", "diem_dang_tien"]], hide_index=True)


# ======================= TRANG 5: QUẢN LÝ (CRUD) =======================
def accommodation_form(key: str, df: pd.DataFrame, default: dict | None = None) -> dict | None:
    """Form nhập thông tin chỗ ở, dùng chung cho Thêm và Sửa."""
    d = default or {}
    cities = options(df, "thanh_pho", CITIES)
    regions = options(df, "vung_mien", REGIONS)
    kinds = options(df, "loai_hinh", ACCOMMODATION_TYPES)
    stars_default = int(d["so_sao"]) if pd.notna(d.get("so_sao")) else None

    def index_of(options, value):
        return options.index(value) if value in options else 0

    with st.form(key, border=True, clear_on_submit=(default is None)):
        name = st.text_input("Tên chỗ ở *", d.get("ten_cho_o", ""))
        c1, c2, c3 = st.columns(3)
        city = c1.selectbox("Thành phố", cities, index=index_of(cities, d.get("thanh_pho")))
        region = c2.selectbox("Vùng miền", regions, index=index_of(regions, d.get("vung_mien")))
        kind = c3.selectbox("Loại hình", kinds, index=index_of(kinds, d.get("loai_hinh")))
        c4, c5, c6, c7 = st.columns(4)
        stars = c4.number_input("Số sao (trống = không xếp hạng)", 1, 5, stars_default)
        price = c5.number_input("Giá/đêm (đ)", 10_000, 1_000_000_000,
                                int(d.get("gia_phong", 500_000)), step=10_000)
        rating = c6.number_input("Điểm (0–10)", 0.0, 10.0,
                                 float(d.get("diem_danh_gia", 8.0)), step=0.1)
        reviews = c7.number_input("Lượt đánh giá", 0, 1_000_000, int(d.get("so_luot_danh_gia", 0)))
        image = st.text_input("Link ảnh (không bắt buộc)", d.get("hinh_anh") or "",
                              placeholder="https://...")
        submitted = st.form_submit_button("Lưu", type="primary", icon=":material/save:")

    if not submitted:
        return None
    if not name.strip():
        st.error("Tên chỗ ở không được để trống.")
        return None
    image = image.strip()
    if image and not image.startswith(("http://", "https://")):
        st.error("Link ảnh phải bắt đầu bằng http:// hoặc https://")
        return None
    return {
        "ten_cho_o": name.strip(), "thanh_pho": city, "vung_mien": region,
        "loai_hinh": kind, "so_sao": stars, "gia_phong": price,
        "diem_danh_gia": round(rating, 1), "so_luot_danh_gia": reviews,
        "ngay_cap_nhat": date.today().isoformat(),
        "hinh_anh": image or None,
    }


def done(message: str):
    """Lưu thông báo rồi tải lại trang để bảng hiển thị dữ liệu mới."""
    st.session_state["message"] = message
    st.rerun()


def page_manage():
    page_header("database", "Quản lý dữ liệu", "Xem, thêm, sửa, xoá chỗ ở trong cơ sở dữ liệu.")
    if "message" in st.session_state:
        st.toast(st.session_state.pop("message"), icon=":material/check_circle:")

    df = db.get_all()
    labels = {row.id: f"#{row.id} – {row.ten_cho_o} ({row.thanh_pho})" for row in df.itertuples()}
    tab_view, tab_add, tab_edit, tab_delete = st.tabs([":material/list: Danh sách", ":material/add: Thêm",
                                                     ":material/edit: Sửa", ":material/delete: Xoá"])

    with tab_view:
        st.caption(f"Có {len(df)} chỗ ở trong cơ sở dữ liệu.")
        show_table(df, hide_index=True)

    with tab_add:
        data = accommodation_form("form_add", df)
        if data:
            new_id = db.add(data)
            done(f"Đã thêm chỗ ở mới (ID {new_id}).")

    with tab_edit:
        if df.empty:
            st.info("Chưa có chỗ ở nào để sửa.")
        else:
            record_id = st.selectbox("Chọn chỗ ở cần sửa", list(labels), format_func=labels.get)
            current = db.get_by_id(record_id)
            st.image(image_of(current["hinh_anh"]), width=240, caption="Ảnh hiện tại")
            data = accommodation_form(f"form_edit_{record_id}", df, current)
            if data:
                db.update(record_id, data)
                done(f"Đã cập nhật chỗ ở ID {record_id}.")

    with tab_delete:
        if df.empty:
            st.info("Chưa có chỗ ở nào để xoá.")
        else:
            record_id = st.selectbox("Chọn chỗ ở cần xoá", list(labels),
                                     format_func=labels.get, key="delete_select")
            selected = db.get_by_id(record_id)
            with st.container(border=True):
                left, right = st.columns([1, 3])
                left.image(image_of(selected["hinh_anh"]), width="stretch")
                right.markdown(f"### {selected['ten_cho_o']}")
                right.caption(f"{selected['loai_hinh']} · {selected['thanh_pho']} · "
                              f"{format_vnd(selected['gia_phong'])}/đêm")
            confirm = st.checkbox("Tôi chắc chắn muốn xoá chỗ ở này")
            if st.button("Xoá", type="primary", icon=":material/delete:", disabled=not confirm):
                db.delete(record_id)
                done(f"Đã xoá chỗ ở ID {record_id}.")


# ======================= ĐIỀU HƯỚNG =======================
pages = st.navigation({
    "Phân tích": [
        st.Page(page_dashboard, title="Thống kê", icon=":material/bar_chart:", default=True),
        st.Page(page_search, title="Tra cứu", icon=":material/search:", url_path="tra-cuu"),
        st.Page(page_compare, title="So sánh điểm đến", icon=":material/compare_arrows:", url_path="so-sanh"),
        st.Page(page_recommend, title="Gợi ý điểm đến", icon=":material/lightbulb:", url_path="goi-y"),
    ],
    "Dữ liệu": [
        st.Page(page_manage, title="Quản lý dữ liệu", icon=":material/database:", url_path="quan-ly"),
    ],
})

with st.sidebar:
    st.markdown(f'<div class="page-header"><div class="icon">{svg("plane", 22)}</div>'
                f'<b style="font-size:1.15rem">Du lịch Việt Nam</b></div>', unsafe_allow_html=True)
    st.caption("Đồ án COMP1804 · Phân tích dữ liệu du lịch")

pages.run()

"""
========================================================================
 File       : src/analysis.py
 Bước       : 5/7 - Phân tích dữ liệu
 Chức năng  : Tính chỉ số tổng quan, thống kê theo nhóm, xếp hạng
              điểm đến theo ngân sách, gợi ý chỗ ở đáng tiền
 Đầu vào    : DataFrame <- database.TravelDB.get_all()
 Đầu ra     : dict / DataFrame -> app.py, charts.py
 Dùng chung : (không)
 Thư viện   : pandas
========================================================================
"""
import pandas as pd


def overview(df: pd.DataFrame) -> dict:
    """Các chỉ số tổng quan."""
    return {
        "so_cho_o": len(df),
        "so_thanh_pho": df["thanh_pho"].nunique(),
        "gia_trung_binh": int(df["gia_phong"].mean()),
        "diem_trung_binh": round(df["diem_danh_gia"].mean(), 2),
    }


def stats_by(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """Thống kê giá và điểm đánh giá theo một cột (thành phố hoặc loại hình)."""
    result = df.groupby(column).agg(
        so_cho_o=("id", "count"),
        gia_tb=("gia_phong", "mean"),
        gia_thap_nhat=("gia_phong", "min"),
        gia_cao_nhat=("gia_phong", "max"),
        diem_tb=("diem_danh_gia", "mean"),
    )
    result["gia_tb"] = result["gia_tb"].round(-3).astype(int)
    result["diem_tb"] = result["diem_tb"].round(2)
    return result.sort_values("diem_tb", ascending=False)


def recommend(df: pd.DataFrame, budget: int, min_rating: float, top_n: int = 5) -> pd.DataFrame:
    """Gợi ý chỗ ở trong ngân sách, đủ điểm tối thiểu, ưu tiên "đáng tiền" nhất.

    Điểm đáng tiền = điểm đánh giá / giá (tính theo triệu đồng).
    """
    result = df[(df["gia_phong"] <= budget) & (df["diem_danh_gia"] >= min_rating)].copy()
    result["diem_dang_tien"] = (result["diem_danh_gia"] / (result["gia_phong"] / 1_000_000)).round(2)
    return result.sort_values("diem_dang_tien", ascending=False).head(top_n)


def rank_destinations(df: pd.DataFrame, budget: int, min_rating: float) -> pd.DataFrame:
    """Xếp hạng thành phố (điểm đến) theo nhu cầu của người dùng.

    Với mỗi thành phố, chỉ xét các chỗ ở vừa ngân sách và đủ điểm tối thiểu:
    - so_lua_chon: có bao nhiêu chỗ ở phù hợp
    - gia_tb, diem_tb: giá và điểm trung bình của các chỗ ở phù hợp đó
    Thứ tự xếp hạng: nhiều lựa chọn hơn -> điểm cao hơn -> giá rẻ hơn.
    """
    suitable = df[(df["gia_phong"] <= budget) & (df["diem_danh_gia"] >= min_rating)]
    result = suitable.groupby("thanh_pho").agg(
        so_lua_chon=("id", "count"),
        gia_tb=("gia_phong", "mean"),
        diem_tb=("diem_danh_gia", "mean"),
    )
    result["gia_tb"] = result["gia_tb"].round(-3).astype(int)
    result["diem_tb"] = result["diem_tb"].round(2)
    return result.sort_values(["so_lua_chon", "diem_tb", "gia_tb"],
                              ascending=[False, False, True])

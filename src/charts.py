"""
========================================================================
 File       : src/charts.py
 Bước       : 6/7 - Trực quan hoá
 Chức năng  : Vẽ biểu đồ Matplotlib; mỗi hàm trả về một Figure
              để app.py hiển thị bằng st.pyplot(fig)
 Đầu vào    : DataFrame thống kê <- analysis.stats_by()
 Đầu ra     : matplotlib Figure -> app.py
 Dùng chung : (không)
 Thư viện   : matplotlib
========================================================================
"""
import matplotlib.pyplot as plt
import pandas as pd

# Cài đặt chung cho mọi biểu đồ: font có dấu tiếng Việt, bỏ khung trên/phải
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.titleweight": "bold",
    "axes.titlesize": 12,
})

PRIMARY = "#0E7C86"   # xanh ngọc - màu chính
ACCENT = "#F4A259"    # cam - màu phụ
PALETTE = ["#0E7C86", "#F4A259", "#5B8E7D", "#BC4B51", "#8CB8D9"]


def _label_bars(ax, bars, fmt="{:,.0f}", horizontal=False):
    """Ghi giá trị lên đầu mỗi cột."""
    for bar in bars:
        if horizontal:
            value = bar.get_width()
            ax.text(value, bar.get_y() + bar.get_height() / 2, " " + fmt.format(value),
                    va="center", fontsize=9)
        else:
            value = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, value, fmt.format(value),
                    ha="center", va="bottom", fontsize=9)


def bar_avg_price(stats: pd.DataFrame):
    """Cột ngang: giá trung bình (nghìn đồng) theo thành phố."""
    data = stats.sort_values("gia_tb")
    fig, ax = plt.subplots(figsize=(7, 4.5))
    bars = ax.barh(data.index, data["gia_tb"] / 1000, color=PRIMARY)
    _label_bars(ax, bars, horizontal=True)
    ax.set_title("Giá trung bình mỗi đêm (nghìn đồng)")
    ax.set_xlim(0, data["gia_tb"].max() / 1000 * 1.15)
    fig.tight_layout()
    return fig


def bar_avg_rating(stats: pd.DataFrame):
    """Cột ngang: điểm đánh giá trung bình theo thành phố."""
    data = stats.sort_values("diem_tb")
    fig, ax = plt.subplots(figsize=(7, 4.5))
    bars = ax.barh(data.index, data["diem_tb"], color=ACCENT)
    _label_bars(ax, bars, fmt="{:.2f}", horizontal=True)
    ax.set_title("Điểm đánh giá trung bình (thang 10)")
    ax.set_xlim(data["diem_tb"].min() - 1, 10)
    fig.tight_layout()
    return fig


def pie_type_share(df: pd.DataFrame):
    """Biểu đồ vành khuyên: tỉ lệ các loại hình chỗ ở."""
    counts = df["loai_hinh"].value_counts()
    fig, ax = plt.subplots(figsize=(5, 4.5))
    ax.pie(counts, labels=counts.index, autopct="%1.0f%%", startangle=90,
           colors=PALETTE, wedgeprops={"width": 0.45, "edgecolor": "white"},
           pctdistance=0.78)
    ax.set_title("Cơ cấu loại hình chỗ ở")
    fig.tight_layout()
    return fig


def compare_cities(stats: pd.DataFrame, cities: list):
    """So sánh các thành phố đã chọn: giá trung bình và điểm trung bình."""
    data = stats.loc[cities]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))

    bars = ax1.bar(data.index, data["gia_tb"] / 1000, color=PRIMARY)
    _label_bars(ax1, bars)
    ax1.set_title("Giá trung bình (nghìn đồng)")

    bars = ax2.bar(data.index, data["diem_tb"], color=ACCENT)
    _label_bars(ax2, bars, fmt="{:.2f}")
    ax2.set_ylim(0, 10.5)
    ax2.set_title("Điểm trung bình")

    for ax in (ax1, ax2):
        plt.setp(ax.get_xticklabels(), rotation=15, ha="right")
    fig.tight_layout()
    return fig

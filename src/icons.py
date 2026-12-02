"""
========================================================================
 File       : src/icons.py
 Bước       : Tài nguyên giao diện
 Chức năng  : Bộ icon SVG dạng nét (phong cách Lucide, giấy phép ISC)
              và ảnh thay thế khi chỗ ở chưa có ảnh
 Đầu vào    : (không)
 Đầu ra     : Chuỗi <svg> / data URI -> app.py
 Dùng chung : (không)
 Thư viện   : base64
========================================================================

Mỗi icon chỉ là phần nội dung bên trong thẻ <svg>; hàm svg() bọc lại thành ảnh hoàn chỉnh.
"""
import base64

ICONS = {
    "chart": '<path d="M3 3v18h18"/><path d="M18 17V9"/><path d="M13 17V5"/><path d="M8 17v-3"/>',
    "search": '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
    "compare": '<circle cx="18" cy="18" r="3"/><circle cx="6" cy="6" r="3"/>'
               '<path d="M13 6h3a2 2 0 0 1 2 2v7"/><path d="M11 18H8a2 2 0 0 1-2-2V9"/>',
    "bulb": '<path d="M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 '
            '1.5 3.5.7.7 1.3 1.5 1.5 2.5"/><path d="M9 18h6"/><path d="M10 22h4"/>',
    "database": '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14a9 3 0 0 0 18 0V5"/>'
                '<path d="M3 12a9 3 0 0 0 18 0"/>',
    "hotel": '<rect x="4" y="2" width="16" height="20" rx="2"/><path d="M9 22v-4h6v4"/>'
             '<path d="M8 6h.01M12 6h.01M16 6h.01M8 10h.01M12 10h.01M16 10h.01M8 14h.01M12 14h.01M16 14h.01"/>',
    "pin": '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/>',
    "money": '<rect x="2" y="6" width="20" height="12" rx="2"/><circle cx="12" cy="12" r="2"/>'
             '<path d="M6 12h.01M18 12h.01"/>',
    "star": '<polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 '
            '5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>',
    "trophy": '<path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6"/><path d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18"/>'
              '<path d="M4 22h16"/><path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22"/>'
              '<path d="M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22"/>'
              '<path d="M18 2H6v7a6 6 0 0 0 12 0V2Z"/>',
    "plane": '<path d="M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2'
             'c-.5-.1-.9.1-1.1.5l-.3.5c-.2.5-.1 1 .3 1.3L9 12l-2 3H4l-1 1 3 2 2 3 1-1v-3l3-2 '
             '3.5 5.3c.3.4.8.5 1.3.3l.5-.2c.4-.3.6-.7.5-1.2z"/>',
}


def svg(name: str, size: int = 24, color: str = "currentColor") -> str:
    """Trả về chuỗi <svg> của icon `name` với kích thước và màu cho trước."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" '
        f'stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>'
    )


def placeholder_image() -> str:
    """Ảnh thay thế khi chỗ ở không có ảnh: khung xám nhạt có icon toà nhà.

    Trả về dạng "data URI" để dùng được ở cả st.image và cột ảnh của bảng.
    """
    image = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="400" height="260" viewBox="0 0 400 260">'
        '<rect width="400" height="260" fill="#E3F1F2"/>'
        '<g transform="translate(164 94) scale(3)" fill="none" stroke="#0E7C86" stroke-width="1.5" '
        f'stroke-linecap="round" stroke-linejoin="round">{ICONS["hotel"]}</g></svg>'
    )
    return "data:image/svg+xml;base64," + base64.b64encode(image.encode()).decode()

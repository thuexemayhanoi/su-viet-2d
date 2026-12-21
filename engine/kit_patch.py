# -*- coding: utf-8 -*-
"""Sửa trang phục theo phim khi một mã kit dùng chung nhiều phim nhưng một chi tiết chỉ đúng cho một số phim.

K10 "Quân Khúc – Dương – Ngô" (P09–P13) mang chữ 吳 (Ngô) trên cờ: đúng cho quân Ngô Quyền (P11–P13) nhưng sai
thời điểm cho quân họ Khúc (P09, 905–930) và Dương Đình Nghệ (P10, 931–937). Kịch bản và tài liệu không ghi chữ trên
cờ của hai họ này, nên để cờ trơn (không bịa chữ khác). 21/12, phát hiện khi xem P09 trận T17.
"""
BANNER_VERSION = "banner-1"
FILM_KIT_PATCH = {
    "P09": {"K10": {"chu_tren_co": ""}},
    "P10": {"K10": {"chu_tren_co": ""}},
}


def patch_for(film_id, kit_id):
    if not BANNER_VERSION or not film_id:
        return None
    return FILM_KIT_PATCH.get(film_id, {}).get(kit_id)


def patch_kits(kits, film_id):
    """bản sao các kit đã vá cho phim; không đổi gì khi phim không có bản vá."""
    if not BANNER_VERSION or film_id not in FILM_KIT_PATCH:
        return kits
    out = dict(kits)
    for kid, p in FILM_KIT_PATCH[film_id].items():
        if kid in out:
            out[kid] = {**out[kid], **p}
    return out

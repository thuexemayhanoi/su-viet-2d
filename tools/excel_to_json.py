# -*- coding: utf-8 -*-
"""Đọc bible/Su_Viet_2D_Series_Bible.xlsx -> data/*.json cho engine.
Chạy lại mỗi khi bạn sửa Excel:  python tools/excel_to_json.py"""
import json, os, sys
from openpyxl import load_workbook

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
XLSX = os.path.join(ROOT, "bible", "Su_Viet_2D_Series_Bible.xlsx")
OUT = os.path.join(ROOT, "data")

SHEETS = {
    "Phim": ("films", ["id", "phan", "ten", "nam", "phut", "chu_tuong", "doi_thu", "tran", "so_tran", "hoi1", "hoi2", "hoi3",
                       "con_vat", "vu_khi", "boi_canh", "quan_tren_man", "nguon", "can_kiem_chung", "trang_thai", "ghi_chu"]),
    "Nhan_vat": ("characters", ["id", "ten", "phe", "thoi_ky", "vai_tro", "hang", "phim", "so_phim", "kit", "vu_khi", "cuoi",
                               "mau", "tao_hinh", "nguon"]),
    "Tran_danh": ("battles", ["id", "ten", "nam", "phim", "phan", "loai", "boi_canh", "chi_huy_viet", "chi_huy_dich", "quan_viet",
                              "quan_dich", "sprite_viet", "sprite_dich", "tong_sprite", "chien_thuat", "pha1", "pha2", "pha3",
                              "ket_qua", "con_vat", "phut", "preset"]),
    "Quan_phuc": ("kits", ["id", "ten", "phe", "thoi_ky", "phim", "binh_chung", "mu", "khien", "mau_ao", "mau_giap", "mau_vien",
                           "mau_da", "mau_co", "chu_tren_co", "ghi_chu"]),
    "Vu_khi": ("weapons", ["id", "ten", "loai", "engine_type", "pham_vi", "phe", "thoi_ky", "dong_tac", "ghi_chu"]),
    "Con_vat_Phuong_tien": ("animals", ["id", "ten", "loai", "engine_type", "phe", "phim", "chuyen_dong", "ghi_chu"]),
    "Boi_canh": ("settings", ["id", "ten", "loai", "preset", "phim", "gio_thoi_tiet", "parallax", "ghi_chu"]),
}


def main(path=XLSX):
    # data_only: lấy giá trị đã tính của công thức (file phải được Excel/LibreOffice lưu một lần)
    wb = load_workbook(path, data_only=True)
    os.makedirs(OUT, exist_ok=True)
    for sheet, (name, keys) in SHEETS.items():
        ws = wb[sheet]
        rows = {}
        for r in ws.iter_rows(min_row=2, values_only=True):
            if not r or not r[0]:
                continue
            rows[str(r[0]).strip()] = {k: v for k, v in zip(keys, r)}
        with open(os.path.join(OUT, name + ".json"), "w", encoding="utf-8") as f:
            json.dump(rows, f, ensure_ascii=False, indent=1)
        print(f"{name}.json: {len(rows)} dòng")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else XLSX)

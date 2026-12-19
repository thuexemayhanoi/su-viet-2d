# -*- coding: utf-8 -*-
"""Dựng file Excel series bible từ dữ liệu trong tools/bible_*.py.
Chạy:  python tools/build_bible.py  ->  bible/Su_Viet_2D_Series_Bible.xlsx
Sau khi đã có file, hãy sửa trực tiếp trong Excel; engine đọc Excel qua tools/excel_to_json.py."""
import os, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.comments import Comment

sys.path.insert(0, os.path.dirname(__file__))
from bible_films import FILMS, PHAN
from bible_chars import CHARS, CROWD_ROLES
from bible_battles import BATTLES
from bible_assets import KITS, WEAPONS, ANIMALS, SETTINGS

OUT = os.path.join(os.path.dirname(__file__), "..", "bible", "Su_Viet_2D_Series_Bible.xlsx")
F = "Arial"
HEAD_FILL = PatternFill("solid", start_color="7B1E1E")
HEAD_FONT = Font(name=F, bold=True, color="FFFFFF", size=10)
BODY = Font(name=F, size=10)
BOLD = Font(name=F, size=10, bold=True)
INPUT_FILL = PatternFill("solid", start_color="FFF59D")
THIN = Side(style="thin", color="D0C4B0")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")
CENTER = Alignment(horizontal="center", vertical="top", wrap_text=True)


def table(ws, headers, rows, widths, center_cols=(), input_cols=()):
    ws.append(headers)
    for c in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=c)
        cell.fill, cell.font, cell.alignment, cell.border = HEAD_FILL, HEAD_FONT, CENTER, BORDER
    for r in rows:
        ws.append(list(r))
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row, max_col=len(headers)):
        for cell in row:
            cell.font, cell.border = BODY, BORDER
            cell.alignment = CENTER if cell.column in center_cols else WRAP
            if cell.column in input_cols:
                cell.fill = INPUT_FILL
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "C2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{ws.max_row}"
    ws.row_dimensions[1].height = 32


def first_year(film_ids, film_year):
    first = film_ids.replace("–", ",").split(",")[0].strip()
    return film_year.get(first, "")


def main():
    wb = Workbook()
    film_year = {f[0]: f[3] for f in FILMS}

    # ---------- Hướng dẫn ----------
    ws = wb.active
    ws.title = "Huong_dan"
    ws.sheet_view.showGridLines = False
    ws["A1"] = "SỬ VIỆT 2D – SERIES BIBLE 50 PHIM CHIẾN TRẬN"
    ws["A1"].font = Font(name=F, size=16, bold=True, color="7B1E1E")
    lines = [
        ("Mục đích", "Kho dữ liệu gốc cho 50 phim hoạt hình 2D lịch sử Việt Nam chống phương Bắc, mỗi phim 20–60 phút, kể chi tiết theo hồi (không tóm tắt). Engine trong repo đọc thẳng file này."),
        ("Cách dùng", "Sửa trực tiếp các sheet. Sau đó chạy:  python tools/excel_to_json.py  để xuất data/*.json cho engine render."),
        ("Ô màu vàng", "Ô dành cho bạn nhập/cập nhật (Trạng thái sản xuất, ghi chú). Các ô số tổng ở sheet Tong_hop là công thức, không gõ đè."),
        ("Mã ID", "P01–P50 phim · NV001… nhân vật · T01–T81 trận · K01–K29 quân phục · V01… vũ khí · CV01… con vật & phương tiện · BC01… bối cảnh. Giữ nguyên ID khi sửa để engine nối dữ liệu."),
        ("Cột 'Nguồn'", "Chính sử / Truyền thuyết / Thần tích / Hư cấu. Cảnh truyền thuyết nên có chữ hoặc lời dẫn báo cho người xem biết."),
        ("Quân số", "'Sử chép' là con số sử liệu ghi, nhiều con số còn tranh luận, không phải số đã kiểm chứng. 'Sprite' là số lính vẽ trên màn ở cảnh lớn nhất (engine)."),
        ("Cần kiểm chứng", "Những chỗ ghi ở cột 'Cần kiểm chứng' nên đối chiếu Đại Việt sử ký toàn thư, Việt sử lược, Lam Sơn thực lục, Hoàng Lê nhất thống chí trước khi viết thoại."),
        ("Engine", "Các cột mũ, khiên, màu hex, engine_type, preset được code đọc để vẽ lính, voi, ngựa, thuyền và chọn kiểu bối cảnh, kiểu trận."),
    ]
    for i, (k, v) in enumerate(lines, start=3):
        ws.cell(row=i, column=1, value=k).font = BOLD
        c = ws.cell(row=i, column=2, value=v)
        c.font, c.alignment = BODY, WRAP
        ws.row_dimensions[i].height = 42
    ws.column_dimensions["A"].width = 18
    ws.column_dimensions["B"].width = 110
    r0 = 3 + len(lines) + 1
    ws.cell(row=r0, column=1, value="Số nhanh").font = Font(name=F, size=12, bold=True, color="7B1E1E")
    quick = [
        ("Số phim", "=COUNTA(Phim!A2:A200)", "0"),
        ("Tổng thời lượng (phút)", "=SUM(Phim!E2:E200)", "#,##0"),
        ("Tổng thời lượng (giờ)", "=B{r}/60", "0.0"),
        ("Số nhân vật có tên", "=COUNTA(Nhan_vat!A2:A500)", "0"),
        ("Số trận đánh", "=COUNTA(Tran_danh!A2:A300)", "0"),
        ("Số bộ quân phục", "=COUNTA(Quan_phuc!A2:A100)", "0"),
        ("Số vũ khí", "=COUNTA(Vu_khi!A2:A200)", "0"),
        ("Số con vật & phương tiện", "=COUNTA(Con_vat_Phuong_tien!A2:A100)", "0"),
        ("Số bối cảnh", "=COUNTA(Boi_canh!A2:A200)", "0"),
    ]
    for j, (k, fml, fmt) in enumerate(quick, start=r0 + 1):
        ws.cell(row=j, column=1, value=k).font = BODY
        c = ws.cell(row=j, column=2, value=fml.replace("{r}", str(j - 1)))
        c.font, c.number_format = BOLD, fmt
        c.alignment = Alignment(horizontal="left")

    # ---------- Phim ----------
    ws = wb.create_sheet("Phim")
    hdr = ["ID", "Phần", "Tên phim", "Năm", "Thời lượng (phút)", "Chủ tướng / nhân vật chính", "Đối thủ",
           "Trận trong phim", "Số trận", "Hồi 1 – Mở màn", "Hồi 2 – Đối đầu", "Hồi 3 – Cao trào và kết",
           "Con vật", "Vũ khí nổi bật", "Bối cảnh chính", "Quân trên màn (cảnh lớn nhất)",
           "Nguồn", "Cần kiểm chứng", "Trạng thái sản xuất", "Ghi chú của bạn"]
    rows = []
    for i, f in enumerate(FILMS, start=2):
        (fid, ph, ten, nam, phut, chu, doi, tran, h1, h2, h3, cv, vk, bc, quan, nguon, kc) = f
        rows.append([fid, PHAN[ph], ten, nam, phut, chu, doi, tran,
                     f'=LEN(H{i})-LEN(SUBSTITUTE(H{i},",",""))+1', h1, h2, h3, cv, vk, bc, quan, nguon, kc, "Chưa làm", ""])
    table(ws, hdr, rows, [6, 22, 26, 14, 10, 26, 24, 12, 7, 50, 50, 50, 16, 24, 14, 12, 26, 26, 14, 24],
          center_cols=(1, 4, 5, 8, 9, 15, 16, 19), input_cols=(19, 20))
    for r in range(2, ws.max_row + 1):
        ws.cell(row=r, column=16).number_format = "#,##0"
        ws.row_dimensions[r].height = 150
    dv = DataValidation(type="list", formula1='"Chưa làm,Kịch bản,Dựng cảnh,Lồng tiếng,Render,QA,Xong"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"S2:S{ws.max_row}")
    ws["E1"].comment = Comment("Đề xuất của bản kế hoạch: 35–60 phút. Sửa tùy kịch bản.", "Series bible")

    # ---------- Nhân vật ----------
    ws = wb.create_sheet("Nhan_vat")
    hdr = ["ID", "Tên", "Phe", "Thời kỳ", "Vai trò", "Hạng", "Phim xuất hiện", "Số phim", "Quân phục (kit)",
           "Vũ khí", "Cưỡi / phương tiện", "Màu nhận diện", "Tạo hình đề xuất", "Nguồn"]
    rows = []
    for i, c in enumerate(CHARS, start=2):
        (ten, phe, vai, hang, phim, kit, vk, cuoi, mau, th, nguon) = c
        rows.append([f"NV{i-1:03d}", ten, phe, first_year(phim, film_year), vai, hang, phim,
                     f'=LEN(G{i})-LEN(SUBSTITUTE(G{i},",",""))+1', kit, vk, cuoi, mau, th, nguon])
    table(ws, hdr, rows, [8, 28, 18, 16, 26, 6, 22, 7, 8, 18, 16, 11, 42, 22], center_cols=(1, 6, 8, 9, 12))
    for r in range(2, ws.max_row + 1):
        hexv = str(ws.cell(row=r, column=12).value or "").lstrip("#")
        if len(hexv) == 6:
            ws.cell(row=r, column=12).fill = PatternFill("solid", start_color=hexv.upper())
            ws.cell(row=r, column=12).font = Font(name=F, size=9, color="FFFFFF" if int(hexv[:2], 16) + int(hexv[2:4], 16) + int(hexv[4:], 16) < 380 else "000000")
    ws["F1"].comment = Comment("A = vai chính (đủ biểu cảm, khẩu hình); B = vai phụ có thoại; C = vai nhỏ/quần chúng có tên.", "Series bible")

    # ---------- Trận đánh ----------
    ws = wb.create_sheet("Tran_danh")
    hdr = ["ID", "Tên trận", "Năm", "Phim", "Phần", "Loại trận", "Bối cảnh", "Chỉ huy phía Việt", "Chỉ huy đối phương",
           "Quân Việt (sử chép)", "Quân đối phương (sử chép)", "Sprite Việt", "Sprite đối phương", "Tổng sprite",
           "Chiến thuật", "Pha 1", "Pha 2", "Pha 3", "Kết quả", "Con vật", "Phút trên màn", "Preset engine"]
    rows = []
    for i, b in enumerate(BATTLES, start=2):
        (tid, ten, nam, phim, loai, bc, cv_, cd, qv, qd, sv, sd, ct, p1, p2, p3, kq, cvat, phut, preset) = b
        rows.append([tid, ten, nam, phim, f"=IFERROR(INDEX(Phim!$B$2:$B$200,MATCH(D{i},Phim!$A$2:$A$200,0)),\"\")",
                     loai, bc, cv_, cd, qv, qd, sv, sd, f"=L{i}+M{i}", ct, p1, p2, p3, kq, cvat, phut, preset])
    table(ws, hdr, rows, [6, 26, 14, 6, 22, 13, 8, 24, 22, 16, 18, 8, 8, 8, 28, 28, 28, 28, 22, 16, 8, 15],
          center_cols=(1, 4, 7, 12, 13, 14, 21, 22))
    for r in range(2, ws.max_row + 1):
        for c in (12, 13, 14):
            ws.cell(row=r, column=c).number_format = "#,##0"
        ws.cell(row=r, column=5).font = Font(name=F, size=10, color="008000")

    # ---------- Quân phục ----------
    ws = wb.create_sheet("Quan_phuc")
    hdr = ["ID", "Tên bộ quân phục", "Phe", "Thời kỳ", "Phim", "Binh chủng", "Mũ (engine)", "Khiên (engine)",
           "Màu áo", "Màu giáp", "Màu viền", "Màu da", "Màu cờ", "Chữ trên cờ", "Ghi chú tạo hình"]
    table(ws, hdr, [list(k) for k in KITS], [6, 30, 16, 14, 16, 34, 14, 14, 10, 10, 10, 10, 10, 12, 36],
          center_cols=(1, 7, 8, 9, 10, 11, 12, 13, 14))
    for r in range(2, ws.max_row + 1):
        for c in range(9, 14):
            hexv = str(ws.cell(row=r, column=c).value or "").lstrip("#")
            if len(hexv) == 6:
                ws.cell(row=r, column=c).fill = PatternFill("solid", start_color=hexv.upper())
                dark = int(hexv[:2], 16) + int(hexv[2:4], 16) + int(hexv[4:], 16) < 380
                ws.cell(row=r, column=c).font = Font(name=F, size=9, color="FFFFFF" if dark else "000000")

    # ---------- Vũ khí ----------
    ws = wb.create_sheet("Vu_khi")
    hdr = ["ID", "Tên", "Loại", "Engine type", "Phạm vi", "Phe dùng", "Thời kỳ", "Động tác", "Ghi chú lịch sử"]
    table(ws, hdr, [list(v) for v in WEAPONS], [6, 26, 12, 14, 8, 26, 16, 26, 36], center_cols=(1, 4, 5))

    # ---------- Con vật & phương tiện ----------
    ws = wb.create_sheet("Con_vat_Phuong_tien")
    hdr = ["ID", "Tên", "Loại", "Engine type", "Phe", "Phim", "Chuyển động cần làm", "Ghi chú"]
    table(ws, hdr, [list(a) for a in ANIMALS], [7, 26, 12, 18, 24, 22, 30, 26], center_cols=(1, 3, 4))

    # ---------- Bối cảnh ----------
    ws = wb.create_sheet("Boi_canh")
    hdr = ["ID", "Tên bối cảnh", "Loại", "Preset engine", "Phim", "Giờ / thời tiết", "Lớp parallax", "Ghi chú"]
    table(ws, hdr, [list(s) for s in SETTINGS], [7, 32, 12, 15, 22, 18, 40, 26], center_cols=(1, 3, 4))

    # ---------- Vai quần chúng ----------
    ws = wb.create_sheet("Vai_quan_chung")
    table(ws, ["Vai", "Phe", "Nhiệm vụ trên chiến trường"], [list(c) for c in CROWD_ROLES], [22, 24, 40])

    # ---------- Tổng hợp ----------
    ws = wb.create_sheet("Tong_hop", 1)
    ws.sheet_view.showGridLines = False
    hdr = ["Phần", "Số phim", "Tổng phút", "Số giờ", "Số trận", "Tổng sprite (mọi trận)"]
    ws.append(hdr)
    for c in range(1, 7):
        cell = ws.cell(row=1, column=c)
        cell.fill, cell.font, cell.alignment, cell.border = HEAD_FILL, HEAD_FONT, CENTER, BORDER
    for k in sorted(PHAN):
        r = ws.max_row + 1
        ws.cell(row=r, column=1, value=PHAN[k])
        ws.cell(row=r, column=2, value=f"=COUNTIF(Phim!$B$2:$B$200,A{r})")
        ws.cell(row=r, column=3, value=f"=SUMIF(Phim!$B$2:$B$200,A{r},Phim!$E$2:$E$200)")
        ws.cell(row=r, column=4, value=f"=C{r}/60")
        ws.cell(row=r, column=5, value=f"=COUNTIF(Tran_danh!$E$2:$E$300,A{r})")
        ws.cell(row=r, column=6, value=f"=SUMIF(Tran_danh!$E$2:$E$300,A{r},Tran_danh!$N$2:$N$300)")
    last = ws.max_row
    r = last + 1
    ws.cell(row=r, column=1, value="TỔNG")
    for c, L in zip(range(2, 7), "BCDEF"):
        ws.cell(row=r, column=c, value=f"=SUM({L}2:{L}{last})")
    for row in ws.iter_rows(min_row=2, max_row=r, max_col=6):
        for cell in row:
            cell.font, cell.border = (BOLD if cell.row == r else BODY), BORDER
            cell.alignment = WRAP if cell.column == 1 else CENTER
    for rr in range(2, r + 1):
        ws.cell(row=rr, column=3).number_format = "#,##0"
        ws.cell(row=rr, column=4).number_format = "0.0"
        ws.cell(row=rr, column=6).number_format = "#,##0"
    for i, w in enumerate([48, 10, 12, 10, 10, 20], start=1):
        ws.column_dimensions[get_column_letter(i)].width = w

    r2 = r + 2
    ws.cell(row=r2, column=1, value="Nhân vật theo hạng").font = Font(name=F, size=12, bold=True, color="7B1E1E")
    for j, (h, mo) in enumerate([("A", "Vai chính"), ("B", "Vai phụ có thoại"), ("C", "Vai nhỏ")], start=r2 + 1):
        ws.cell(row=j, column=1, value=f"Hạng {h} – {mo}").font = BODY
        c = ws.cell(row=j, column=2, value=f'=COUNTIF(Nhan_vat!$F$2:$F$500,"{h}")')
        c.font, c.alignment = BOLD, CENTER

    r3 = r2 + 5
    ws.cell(row=r3, column=1, value="Nhân vật theo nguồn").font = Font(name=F, size=12, bold=True, color="7B1E1E")
    for j, key in enumerate(["Chính sử", "Truyền thuyết", "Thần tích", "Hư cấu", "truyền tụng"], start=r3 + 1):
        ws.cell(row=j, column=1, value=f"Có chữ '{key}'").font = BODY
        c = ws.cell(row=j, column=2, value=f'=COUNTIF(Nhan_vat!$N$2:$N$500,"*{key}*")')
        c.font, c.alignment = BOLD, CENTER

    r4 = r3 + 7
    ws.cell(row=r4, column=1, value="Tiến độ sản xuất").font = Font(name=F, size=12, bold=True, color="7B1E1E")
    for j, st in enumerate(["Chưa làm", "Kịch bản", "Dựng cảnh", "Lồng tiếng", "Render", "QA", "Xong"], start=r4 + 1):
        ws.cell(row=j, column=1, value=st).font = BODY
        c = ws.cell(row=j, column=2, value=f'=COUNTIF(Phim!$S$2:$S$200,"{st}")')
        c.font, c.alignment = BOLD, CENTER
        p = ws.cell(row=j, column=3, value=f"=IFERROR(B{j}/COUNTA(Phim!$A$2:$A$200),0)")
        p.number_format, p.font, p.alignment = "0%", BODY, CENTER

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    wb.save(OUT)
    print("saved", os.path.abspath(OUT))


if __name__ == "__main__":
    main()

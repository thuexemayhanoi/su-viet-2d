# Hướng dẫn cho Claude khi làm việc trong repo này

- Nguồn dữ liệu gốc là `bible/Su_Viet_2D_Series_Bible.xlsx`. Sửa Excel trước, rồi chạy `python tools/excel_to_json.py`; không sửa tay `data/*.json`.
- Giữ nguyên các mã ID (P01–P50, NV…, T01–T81, K01–K29, V…, CV…, BC…) vì engine và kịch bản trận nối dữ liệu bằng ID.
- Trước khi render cả trận, xuất vài khung bằng `--stills` và xem ảnh; render cả trận chỉ khi khung hình đã ổn.
- Không đưa máu me vào phim. Chi tiết truyền thuyết phải giữ nhãn "truyền thuyết" trong lời dẫn.
- Không commit video hay thư mục `out/` (đã có trong .gitignore).
- Chỉ dùng công cụ miễn phí, chạy trên CPU; không gọi API trả phí.

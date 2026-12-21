# -*- coding: utf-8 -*-
"""Kiểm kê tài sản cho 50 phim P01–P50 (và 81 trận T01–T81 gắn vào phim).

Đọc kịch bản (screenplay/films, screenplay/battles), kế hoạch đạo diễn
(screenplay/director/...), file trận của engine (battles/*.json) và Excel đã xuất
(data/*.json) để lập danh sách tài sản mỗi phim cần, rồi đối chiếu với
engine/assets/<loại>/<ID>.py, bible/assets_progress.json (kết quả asset_check) và
một lần dựng thử (smoke render) từng tài sản.

Ra:
  docs/production/ASSET_GAP.csv   một dòng cho mỗi (phim, tài sản)
  docs/production/ASSET_GAP.md    tóm tắt đọc được theo từng phim

Chạy:  nice -n 10 python tools/asset_inventory.py [--no-render] [--png] [--films P13,P14]
  --no-render  bỏ dựng thử (chỉ dựa vào assets_progress.json)
  --png        lưu bảng xem trước của mọi tài sản được dùng vào out/asset_previews/inventory/

Chỉ đọc; không sửa Excel, data/*.json, kịch bản hay tài sản.
"""
import argparse
import collections
import csv
import glob
import json
import os
import re
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, ROOT)
OUT_CSV = os.path.join(ROOT, "docs", "production", "ASSET_GAP.csv")
OUT_MD = os.path.join(ROOT, "docs", "production", "ASSET_GAP.md")
PREV_DIR = os.path.join(ROOT, "out", "asset_previews", "inventory")
PROVISIONAL = os.path.join(ROOT, "engine", "assets", "provisional.json")


def jload(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8") as f:
        return json.load(f)


# --------------------------------------------------------------- từ điển nhận diện
def W(word):
    """Khớp nguyên từ (Unicode) và không phân biệt hoa thường."""
    return r"(?<![\wÀ-ỹ])" + word + r"(?![\wÀ-ỹ])"


# (mẫu regex, mã, loại, ghi chú). Thứ tự quan trọng: mẫu cụ thể đứng trước.
# Mã bắt đầu bằng "?" là đạo cụ chưa có mã Excel; tên sau dấu ":" là nhãn hiển thị.
VISUAL_LEX = [
    # phương tiện / con vật (CV)
    (W("hỏa thuyền") + "|" + W("thuyền lửa"), "V35", "weapon_prop", ""),
    (W("thuyền độc mộc") + "|" + W("độc mộc"), "CV16", "vehicle", ""),
    (W("lâu thuyền") + "|" + W("thuyền lầu") + "|" + W("thuyền lớn") + "|" + W("chiến thuyền (?:nam hán|hán|tống|nguyên|minh|thanh)"), "CV17", "vehicle", ""),
    (W("thuyền lương") + "|" + W("thuyền chở lương"), "CV18", "vehicle", ""),
    (W("thuyền chiến tây sơn") + "|" + W("thuyền tây sơn"), "CV19", "vehicle", ""),
    (W("thuyền xiêm") + "|" + W("chiến thuyền xiêm"), "CV20", "vehicle", ""),
    (W("thuyền dân") + "|" + W("thuyền chài") + "|" + W("thuyền nan") + "|" + W("đò") + "|" + W("ghe") + "|" + W("thuyền nhỏ"),
     "CV16", "vehicle", "thuyền dân: CV16 với kit dân thường (K28), không lính"),
    (W("thuyền") + "|" + W("chiến thuyền") + "|" + W("đoàn thuyền"), "CV15", "vehicle", ""),
    (W("voi trắng"), "CV03", "animal", ""),
    (W("voi tướng") + "|" + W("voi có lọng"), "CV02", "animal", ""),
    (W("voi thồ"), "CV04", "animal", ""),
    (W("voi") + "|" + W("voi chiến") + "|" + W("bầy voi"), "CV01", "animal", ""),
    (W("ngựa mông cổ"), "CV07", "animal", ""),
    (W("ngựa") + "|" + W("kỵ binh") + "|" + W("vó ngựa"), "CV05", "animal", "ngựa: CV05 Việt / CV06 phương Bắc theo phe"),
    (W("trâu"), "CV09", "animal", ""),
    (W("cá sấu"), "CV10", "animal", ""),
    (W("cò") + "|" + W("vạc") + "|" + W("chim nước") + "|" + W("đàn chim") + "|" + W("cánh chim"), "CV11", "animal", ""),
    (W("quạ"), "CV12", "animal", ""),
    (W("ngỗng"), "CV13", "animal", ""),
    (W("rùa") + "|" + W("rùa vàng") + "|" + W("thần kim quy"), "CV14", "animal", ""),
    (W("kiệu"), "CV21", "vehicle", ""),
    (W("xe chở súng") + "|" + W("xe pháo"), "CV22", "vehicle", ""),
    # vũ khí / đạo cụ có mã V
    (W("cọc") + "|" + W("bãi cọc") + "|" + W("cọc gỗ"), "V25", "weapon_prop", ""),
    (W("chông") + "|" + W("chông tre"), "V26", "weapon_prop", ""),
    (W("lũy")+ r"(?! tre)" + "|" + W("phòng tuyến") + "|" + W("chiến lũy"), "V27", "weapon_prop", ""),
    (W("thang mây") + "|" + W("bắc thang") + "|" + W("thang leo") + "|" + W("thang dây"), "V28", "weapon_prop", ""),
    (W("máy bắn đá") + "|" + W("pháo đá") + "|" + W("máy ném đá"), "V29", "weapon_prop", ""),
    (W("xe phá cổng") + "|" + W("xe công thành") + "|" + W("phá cổng"), "V30", "weapon_prop", ""),
    (W("súng thần cơ"), "V31", "weapon_prop", ""),
    (W("hỏa hổ"), "V32", "weapon_prop", ""),
    (W("hỏa mai") + "|" + W("súng") + "|" + W("súng hỏa mai"), "V33", "weapon_prop", "súng: V31 (thế kỷ 15) / V33 (thế kỷ 18) theo thời kỳ"),
    (W("đại bác") + "|" + W("pháo") + r"(?! đá| hoa)" + "|" + W("khẩu pháo"), "V34", "weapon_prop", ""),
    (W("dùi đục") + "|" + W("đục thuyền"), "V36", "weapon_prop", ""),
    (W("phóng lao") + "|" + W("ngọn lao") + "|" + W("cây lao") + "|" + W("mũi lao"), "V37", "weapon_prop", ""),
    (W("cờ") + "|" + W("lá cờ") + "|" + W("cờ lệnh") + "|" + W("cờ hiệu") + "|" + W("ngọn cờ"), "V38", "weapon_prop", ""),
    (W("trống đồng"), "?trong_dong:trống đồng (hiện vật)", "prop_new", ""),
    (W("trống trận") + "|" + W("tiếng trống") + "|" + W("đánh trống") + "|" + W("hồi trống") + "|" + W("dùi trống") + "|"
     + W("mặt trống") + "|" + W("chiếc trống") + "|" + W("trống lệnh") + "|" + W("nhịp trống") + "|" + W("trống lớn"), "V39", "weapon_prop", ""),
    (W("tù và") + "|" + W("chiêng") + "|" + W("cồng"), "V40", "weapon_prop", ""),
    (W("kiếm thuận thiên") + "|" + W("gươm thuận thiên") + "|" + W("gươm thần") + "|" + W("trả gươm"), "V41", "weapon_prop", ""),
    (W("kiếm thượng phương"), "V42", "weapon_prop", ""),
    (r"(?<!cổ )(?<!Cổ )" + W("loa") + "|" + W("loa truyền"), "V43", "weapon_prop", ""),
    (W("cầu phao"), "V44", "weapon_prop", ""),
    (r"(?<!bạn )" + W("bè") + "|" + W("bè tre") + "|" + W("bè gỗ"), "V45", "weapon_prop", ""),
    (W("nỏ liên châu") + "|" + W("nỏ thần"), "V03", "weapon_prop", ""),
    (W("nỏ") + "|" + W("cung nỏ"), "V04", "weapon_prop", "nỏ: V04 Việt / V05 phương Bắc theo phe"),
    (W("cung tên") + "|" + W("cánh cung") + "|" + W("bắn cung") + "|" + W("cung thủ") + "|" + W("mũi tên") + "|" + W("bắn tên") + "|" + W("loạt tên") + "|" + W("mưa tên"),
     "V07", "weapon_prop", ""),
    (W("hỏa tiễn") + "|" + W("tên lửa"), "V10", "weapon_prop", ""),
    (W("đại đao") + "|" + W("yển nguyệt"), "V14", "weapon_prop", ""),
    (W("đao") + r"(?! phủ)", "V13", "weapon_prop", ""),
    (W("thanh kiếm") + "|" + W("lưỡi kiếm") + "|" + W("rút kiếm") + "|" + W("mài kiếm") + "|" + W("chuôi kiếm") + "|" + W("kiếm báu") + "|"
     + W("thanh gươm") + "|" + W("lưỡi gươm") + "|" + W("mài gươm") + "|" + W("rút gươm") + "|" + W("gươm"), "V12", "weapon_prop",
     "kiếm: V11 đồng (Âu Lạc) / V12 / V13 đao Việt theo thời kỳ"),
    (W("ngọn giáo") + "|" + W("mũi giáo") + "|" + W("cây giáo") + "|" + W("cán giáo") + "|" + W("giáo dài") + "|" + W("lính giáo") + "|" + W("giáo mác"),
     "V02", "weapon_prop", ""),
    (W("khiên") + "|" + W("tấm mộc") + "|" + W("khiên mây"), "V21", "weapon_prop", "khiên: V21 Việt / V22 phương Bắc theo phe"),
    (W("cây kích") + "|" + W("ngọn kích") + "|" + W("mũi kích"), "V15", "weapon_prop", ""),
    (W("câu liêm"), "V20", "weapon_prop", ""),
    (W("gậy"), "V19", "weapon_prop", ""),
    (W("dao găm"), "V18", "weapon_prop", ""),
    (W("rìu"), "V17", "weapon_prop", ""),
    # đạo cụ thường ngày chưa có mã Excel (mã DC.. tạm, xem engine/assets/provisional.json)
    (W("bát nước") + "|" + W("chén nước") + "|" + W("bát") + r"(?! ngát| nàn| nạn| quái| âm| tràng)" + "|" + W("chén"), "DC01", "prop_new", ""),
    (W("giỏ") + "|" + W("thúng") + "|" + W("rổ") + "|" + W("quang gánh") + "|" + W("đan tre"), "DC02", "prop_new", ""),
    (W("mái chèo") + "|" + W("chèo") + r"(?! thuyền)", "DC03", "prop_new", ""),
    (W("tay nải") + "|" + r"(?<!khó )" + W("khăn") + "|" + W("vạt vải") + "|" + W("bọc vải") + "|" + W("miếng vải") + "|" + W("vải"), "DC04", "prop_new", ""),
    (r"(?<!cửa )" + W("sổ") + "|" + W("văn tự") + "|" + W("văn thư") + "|" + W("cuốn sách") + "|" + W("bản sách") + "|" + W("trang sách") + "|" + W("sách cổ") + "|" + W("lá thư") + "|" + W("bức thư") + "|" + W("thư từ") + "|"
     + W("chiếu chỉ") + "|" + W("chiếu thư") + "|" + W("tờ chiếu") + "|" + W("cuộn giấy") + "|" + W("cuộn thư") + "|" + W("sắc phong"),
     "DC05", "prop_new", ""),
    (W("thẻ quan") + "|" + W("thẻ bài") + "|" + W("thẻ ngà") + "|" + W("hốt") + "|" + W("ấn tín") + "|" + W("ấn vàng") + "|" + W("ấn ngọc") + "|"
     + W("trao ấn") + "|" + W("chiếc ấn") + "|" + W("triện"), "DC06", "prop_new", ""),
    (W("thẻ") + "|" + W("tấm thẻ"), "GFX_CARD", "graphic", "thẻ chữ trên màn hình (thẻ tên, thẻ sử liệu)"),
    (W("đèn") + "|" + W("đèn dầu") + "|" + W("ngọn đèn"), "DC07", "prop_new", ""),
    (W("đuốc") + "|" + W("bó đuốc"), "?duoc:đuốc", "prop_new", ""),
    (W("nến"), "DC13", "prop_new", ""),
    (W("lọng") + "|" + W("tán lọng"), "?long:lọng", "prop_new", ""),
    (W("lưới") + "|" + W("kéo vó") + "|" + W("cất vó"), "DC08", "prop_new", ""),
    (W("bia") + "|" + W("bia đá") + "|" + W("văn bia"), "DC11", "prop_new", ""),
    (W("chum") + "|" + W("chiếc vò") + "|" + W("vò rượu") + "|" + W("vò nước") + "|" + W("hũ") + "|" + W("ấm trà") + "|" + W("ấm nước") + "|" + W("ấm đất"), "DC12", "prop_new", ""),
    (W("án thư") + "|" + W("sập") + r"(?! xuống| đổ)" + "|" + W("trên bàn") + "|" + W("mặt bàn") + "|" + W("bàn viết") + "|" + W("bàn thờ") + "|" + W("chiếc bàn") + "|" + W("bàn gỗ") + "|" + W("ghế"), "DC09", "prop_new", ""),
    (W("chiếu cói") + "|" + W("manh chiếu"), "DC09", "prop_new", "form='chieu'"),
    (W("lương thực") + "|" + W("bao gạo") + "|" + W("thóc"), "DC10", "prop_new", ""),
    # bản đồ / đồ họa
    (W("bản đồ") + "|" + W("sơ đồ"), "MAP", "map", ""),
    (W("dòng thời gian") + "|" + W("trục năm") + "|" + W("mốc năm") + "|" + W("trục thời gian"), "GFX_TIMELINE", "graphic", ""),
]
VISUAL_LEX = [(re.compile(p, re.I), i, t, n) for p, i, t, n in VISUAL_LEX]

# Âm thanh: (mẫu, mã, khả năng engine/audio.py, hàm/cách làm)
SOUND_LEX = [
    (W("gió") + "|" + W("gió sông") + "|" + W("gió biển"), "AMB:gio", "yes", "wind (lọc thông thấp nhiễu) trong cmd_mix"),
    (W("sóng") + "|" + r"(?<!đất )" + W("nước") + "|" + W("thủy triều") + "|" + W("triều") + "|" + W("sông") + "|" + W("suối"), "AMB:nuoc", "yes",
     "lớp nước tự bật khi preset river/sea/swamp; cảnh không phải trận cần gọi riêng"),
    (W("mưa") + "|" + W("sấm"), "AMB:mua", "yes", "tools/film_foley.rain_bed (mưa nhỏ/vừa/to, giọt, sấm xa)"),
    (W("trống nghi lễ") + "|" + W("trống lễ") + "|" + W("trống đồng"), "SFX:trong_le", "yes", "tools/film_foley.drum_track: trống lễ (s_trong_da) và trống đồng (s_trong_dong)"),
    (W("trống trận") + "|" + W("tiếng trống") + "|" + W("trống") + r"(?! rỗng| vắng)", "SFX:trong", "yes", "s_drum"),
    (W("tù và") + "|" + W("kèn"), "SFX:tu_va", "yes", "s_horn"),
    (W("chiêng") + "|" + W("cồng") + "|" + W("chuông") + "|" + W("mõ"), "SFX:chieng", "yes", "tools/film_foley.s_chieng (chiêng, chuông chùa, chuông nhỏ); mõ: s_go('mo')"),
    (W("hò reo") + "|" + W("reo hò") + "|" + W("tiếng hô") + "|" + W("hô vang") + "|" + W("đám đông") + "|" + W("tiếng quân") + "|" + W("ồn ào"), "AMB:dam_dong", "yes", "crowd roar trong cmd_mix"),
    (W("bước chân") + "|" + W("tiếng bước") + "|" + W("hành quân"), "SFX:buoc", "yes", "steps trong cmd_mix"),
    (W("vó ngựa") + "|" + W("ngựa"), "SFX:vo_ngua", "yes", "s_gallop"),
    (W("voi") + "|" + W("voi rống"), "SFX:voi", "yes", "s_elephant"),
    (W("tên bay") + "|" + W("tiếng tên") + "|" + W("mưa tên") + "|" + W("dây cung") + "|" + W("nỏ") + "|" + W("cung"), "SFX:ten", "yes", "s_whoosh"),
    (W("binh khí") + "|" + W("kiếm") + "|" + W("đao") + "|" + W("giáo") + "|" + W("va chạm") + "|" + W("giao chiến") + "|" + W("chạm"), "SFX:binh_khi", "yes", "s_clash"),
    (W("lửa") + "|" + W("cháy") + "|" + W("bập bùng") + "|" + W("đuốc"), "AMB:lua", "yes", "fire crackle trong cmd_mix"),
    (W("súng") + "|" + W("hỏa mai"), "SFX:sung", "yes", "s_shot"),
    (W("đại bác") + "|" + W("pháo") + "|" + W("nổ"), "SFX:phao", "yes", "s_cannon"),
    (W("gãy") + "|" + W("vỡ") + "|" + W("đổ") + "|" + W("đập") + "|" + W("va") + "|" + W("thuyền va"), "SFX:va_dap", "yes", "s_thud"),
    (W("té nước") + "|" + W("bắn nước") + "|" + W("rơi xuống nước") + "|" + W("lật thuyền") + "|" + W("mạn thuyền") + "|" + W("sóng chạm"), "SFX:te_nuoc", "yes", "s_splash"),
    (W("mái chèo") + "|" + W("chèo"), "SFX:mai_cheo", "yes", "tools/film_foley.s_cheo (khua nước, xoáy, cọc chèo gỗ, giọt) theo nhịp"),
    (W("im lặng") + "|" + W("im nhạc") + "|" + W("khoảng lặng") + "|" + W("lặng"), "MUS:im", "yes", "không đặt nhạc (đã có trong mix)"),
    (W("sáo") + "|" + W("sáo chủ đề") + "|" + W("nhạc chủ đề") + "|" + W("chủ đề"), "MUS:sao_chu_de", "yes",
     "tools/film_foley.s_sao_motif: motif sáo chủ đề cố định của series (+ nốt sáo xa trong pentatonic_pad)"),
    (W("đàn") + "|" + W("nhạc dây") + "|" + W("đàn dây") + "|" + W("đàn bầu") + "|" + W("đàn tranh"), "MUS:dan_day", "yes", "pentatonic_pad (drone dây) + tools/film_foley.s_gay (dây trầm, đàn tranh, đàn bầu luyến)"),
    (W("nhạc") + "|" + W("nhạc nền") + "|" + W("nhạc thưa"), "MUS:nen", "yes", "pentatonic_pad"),
    (W("chim") + "|" + W("chim nước") + "|" + W("tiếng chim") + "|" + W("cò") + "|" + W("quạ"), "SFX:chim", "yes", "tools/film_foley.birds_bed (chim ngày, bình minh, chim nước, chim xa, cu gáy)"),
    (W("lá") + "|" + W("xào xạc") + "|" + W("lau") + "|" + W("sậy") + "|" + W("tiếng lá"), "AMB:la", "yes", "tools/film_foley.leaves_bed (lá theo cơn gió, lá khô, lau sậy, lá tre, cỏ)"),
    (W("vải") + "|" + W("áo") + "|" + W("sột soạt") + "|" + W("tiếng vải"), "SFX:vai", "yes", "tools/film_foley.s_vai (vải/áo sột soạt, cờ/buồm phần phật)"),
    (W("tre") + "|" + W("đan tre") + "|" + W("đan lát") + "|" + W("tiếng đan") + "|" + W("giỏ") + "|" + W("đồ dùng tre") + "|" + W("đồ tre"), "SFX:tre", "yes", "tools/film_foley.s_tre (kẽo kẹt, gõ tre, đan nan/giỏ) + s_tre_note (nhạc tre)"),
    (W("bát") + "|" + W("chén") + "|" + W("gốm") + "|" + W("ấm"), "SFX:bat", "yes", "tools/film_foley.s_bat (gốm chạm/đặt, bát gỗ, đồng chạm, rót nước)"),
    (W("bút") + "|" + W("viết") + "|" + W("giấy") + "|" + W("lật trang"), "SFX:but", "yes", "tools/film_foley.s_but (bút lông, giấy sột soạt, lật trang, gấp giấy)"),
    (W("côn trùng") + "|" + W("dế") + "|" + W("ếch") + "|" + W("ve"), "AMB:con_trung", "yes", "tools/film_foley.insects_bed (dế/côn trùng đêm, ếch nhái)"),
    (W("khóc") + "|" + W("thở") + "|" + W("thì thầm") + "|" + W("tiếng thở"), "SFX:hoi_tho", "partial", "hơi thở không thanh: tools/film_foley.s_tho (hít/thở ra, thở dài, thở gấp, chỉ trong khoảng lặng); khóc/thì thầm vẫn cần thu/TTS vai, không dùng MC"),
]
SOUND_LEX = [(re.compile(p, re.I), i, c, n) for p, i, c, n in SOUND_LEX]

BIBLE_KIND = {"NV": "characters", "BC": "settings"}


# --------------------------------------------------------------- tiện ích niên đại
def film_year(nam):
    """'năm 938' -> 938; 'khoảng 208–179 TCN' -> -208; 'Tết Kỷ Dậu 1789' -> 1789."""
    if not nam:
        return None
    m = re.findall(r"\d+", nam)
    if not m:
        return None
    y = int(m[0])
    return -y if "TCN" in nam else y


def era_ranges(thoi_ky):
    """Khoảng năm (lo, hi) từ chuỗi thời kỳ Excel; None = mọi thời kỳ / không rõ."""
    s = (thoi_ky or "").strip().lower()
    if not s or "mọi" in s or "không rõ" in s:
        return None
    neg = "tcn" in s
    sign = -1 if neg else 1
    out = []
    m = re.search(r"trước thế kỷ (\d+)", s)
    if m:
        return [(-10 ** 6, int(m.group(1)) * 100)]
    m = re.search(r"từ thế kỷ (\d+)", s)
    if m:
        return [((int(m.group(1)) - 1) * 100, 10 ** 6)]
    for a, b in re.findall(r"thế kỷ (\d+)\s*[–-]\s*(\d+)", s):
        a, b = int(a), int(b)
        if neg:
            out.append((-a * 100, -(b - 1) * 100))
        else:
            out.append(((a - 1) * 100, b * 100))
    if not out:
        m = re.search(r"thế kỷ ([\d,\s]+)", s)
        if m:
            for c in re.findall(r"\d+", m.group(1)):
                c = int(c)
                out.append((-(c * 100), -((c - 1) * 100)) if neg else ((c - 1) * 100, c * 100))
    if not out:
        for y in re.findall(r"\d{3,4}", s):
            y = int(y) * sign
            out.append((y - 40, y + 40))
    return out or None


def in_era(year, ranges):
    if year is None or ranges is None:
        return True
    return any(lo <= year <= hi for lo, hi in ranges)


def films_of(field):
    """'P11, P13' / 'P21–P32' / 'Mọi phim' -> set, hoặc None (= mọi phim)."""
    s = (field or "").strip()
    if not s or re.search(r"mọi|nhiều|thủy chiến", s, re.I):
        return None
    out = set()
    for a, b in re.findall(r"P(\d+)\s*[–-]\s*P(\d+)", s):
        out.update(f"P{i:02d}" for i in range(int(a), int(b) + 1))
    out.update(re.findall(r"P\d{2}", s))
    return out or None


def sentences_mentioning(texts, token):
    out = []
    for t in texts:
        for s in re.split(r"(?<=[.;])\s+", t or ""):
            if token in s:
                out.append(s.strip())
    return out


# --------------------------------------------------------------- dữ liệu nguồn
class Bible:
    def __init__(self):
        self.chars = jload("data", "characters.json")
        self.weapons = jload("data", "weapons.json")
        self.animals = jload("data", "animals.json")
        self.settings = jload("data", "settings.json")
        self.kits = jload("data", "kits.json")
        self.films = jload("data", "films.json")
        self.battles = jload("data", "battles.json")
        p = os.path.join(ROOT, "bible", "assets_progress.json")
        self.progress = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
        self.prov = json.load(open(PROVISIONAL, encoding="utf-8")) if os.path.exists(PROVISIONAL) else {}
        self.type_ids = collections.defaultdict(list)          # engine_type -> [(ID, phe)]
        for k, v in self.animals.items():
            self.type_ids[v.get("engine_type")].append((k, (v.get("phe") or "").lower()))
        rig = open(os.path.join(ROOT, "engine", "rig.py"), encoding="utf-8").read()
        self.helmets = set(re.findall(r'style == "(\w+)"', rig.split("def _weapon")[0].split("def _helmet")[1]))
        self.helmets.add("none")
        self.shields = set(re.findall(r'style == "(\w+)"', rig.split("def _shield")[1].split("def draw_human")[0]))
        self.shields.add("none")

    def asset_kind(self, iid):
        if iid.startswith("NV"):
            return "characters"
        if iid.startswith("BC"):
            return "settings"
        if iid.startswith("V") and iid[1:].isdigit():
            return "props"
        if iid.startswith("CV"):
            return "props" if (self.animals.get(iid) or {}).get("loai") == "Phương tiện" else "animals"
        if iid in self.prov:
            return self.prov[iid].get("kind")
        return None

    def name(self, iid):
        for d in (self.chars, self.settings, self.weapons, self.animals, self.kits):
            if iid in d:
                return d[iid].get("ten", "")
        if iid in self.prov:
            return self.prov[iid].get("ten", "")
        return {"GFX_CARD": "thẻ chữ trên màn hình", "QC01": "Quân lính (vai quần chúng theo kit)"}.get(
            iid, "bản đồ" if iid.startswith("MAP_") else "trục năm / dòng thời gian" if iid.startswith("GFX_TL_") else "")

    def kit_of(self, iid):
        row = self.chars.get(iid) or {}
        kid = (row.get("kit") or "").strip()
        return self.kits.get(kid) or self.kits.get("K15")

    def unit_asset(self, unit, kit):
        """Giống engine/sprites.SpriteCache._asset_for: thân thuyền/ngựa/voi -> ID tài sản."""
        if unit in ("elephant", "elephant_white"):
            fam = ["elephant_white"] if unit == "elephant_white" else ["elephant_war", "elephant_general"]
        elif unit.startswith("cav_") or unit == "general_horse":
            fam = ["horse_mongol"] if kit.get("mu") == "mongol_fur" else ["horse_war", "horse_small", "horse_armored", "horse_mongol"]
        elif unit.startswith("boat_"):
            fam = [unit]
        else:
            return None
        text = " ".join(str(v) for v in kit.values()).lower()
        best, bs = None, -1
        for et in fam:
            for iid, phe in self.type_ids.get(et, []):
                if not os.path.exists(os.path.join(ROOT, "engine", "assets", self.asset_kind(iid) or "", f"{iid}.py")):
                    continue
                sc = sum(1 for tok in phe.replace(";", ",").split(",") if tok.strip() and tok.strip() in text)
                if sc > bs:
                    best, bs = iid, sc
        return best


def works():
    """Các tác phẩm (phim + trận) kèm phim cha."""
    out = []
    for p in sorted(glob.glob(os.path.join(ROOT, "screenplay", "films", "P*.json"))):
        d = json.load(open(p, encoding="utf-8"))
        out.append(("film", d["id"], d["id"], d))
    for p in sorted(glob.glob(os.path.join(ROOT, "screenplay", "battles", "T*.json"))):
        d = json.load(open(p, encoding="utf-8"))
        out.append(("battle", d["id"], d.get("film") or "", d))
    return out


def director_of(kind, wid):
    p = os.path.join(ROOT, "screenplay", "director", "films" if kind == "film" else "battles", f"{wid}.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def visual_text(sc):
    parts = []
    for k in ("beats", "camera", "light", "label"):
        v = sc.get(k)
        if isinstance(v, list):
            parts.extend(str(x) for x in v)
        elif v:
            parts.append(str(v))
    for b in sc.get("beat_timeline") or []:
        parts.append(str(b.get("description", "")))
    return " \n ".join(parts)


def dialogue_text(sc):
    return " \n ".join(str(l.get("text", "")) for l in sc.get("lines") or [])


def lex_hits(vt, dt):
    """Mẫu cụ thể thắng mẫu chung: một đoạn chữ đã khớp ('thuyền dân') không khớp lại ('thuyền')."""
    out = {}
    for src, txt in (("beats", vt), ("thoại (nhắc tới)", dt)):
        spans = []
        for rx, iid, typ, note in VISUAL_LEX:
            for mt in rx.finditer(txt):
                a, b = mt.span()
                if any(a < y and x < b for x, y in spans):
                    continue
                spans.append((a, b))
                if iid not in out:
                    out[iid] = (iid, typ, note, src)
    return list(out.values())


# --------------------------------------------------------------- dựng thử
def smoke(bible, kind, iid, png=None):
    """Dựng bảng xem trước như asset_check; trả (ok, ms_mỗi_lần_vẽ, lỗi)."""
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import claude_build_assets as cb   # cùng hàm render bảng xem trước với tools/asset_check.py
    path = os.path.join(ROOT, "engine", "assets", kind, f"{iid}.py")
    if not os.path.exists(path):
        return False, None, "không có file"
    row = bible.chars.get(iid) or bible.weapons.get(iid) or bible.animals.get(iid) or bible.settings.get(iid) or {}
    kit = cb.kit_for(kind, row, bible.kits)
    tmp = None
    if png is None:
        fd, tmp = tempfile.mkstemp(suffix=".png")
        os.close(fd)
        png = tmp
    try:
        ms = cb.preview(kind, path, kit, png)
        n = {"characters": 19, "props": 4, "animals": 4}.get(kind, 2)
        return True, ms / n, ""
    except Exception as e:                                  # noqa: BLE001 — báo lỗi tài sản, không dừng kiểm kê
        return False, None, f"{type(e).__name__}: {e}"[:160]
    finally:
        if tmp and os.path.exists(tmp):
            os.remove(tmp)


def smoke_draw(kind, iid, png=None):
    """Bản đồ/đồ họa (không có trong asset_check): vẽ thử 1280×720 mọi preset; trả (ok, ms_mỗi_lần_vẽ, lỗi)."""
    import importlib.util
    import time
    import cairo
    path = os.path.join(ROOT, "engine", "assets", kind, f"{iid}.py")
    if not os.path.exists(path):
        return False, None, "không có file"
    try:
        spec = importlib.util.spec_from_file_location(f"inv_{kind}_{iid}", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        presets = (getattr(mod, "META", {}) or {}).get("presets") or [None]
        W, H = 1280, 720
        times, last = [], None
        for pr in presets:
            for tt in (0.5, 6.0, 6.5):
                surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
                ctx = cairo.Context(surf)
                t0 = time.perf_counter()
                if pr is None:
                    mod.draw(ctx, W, H, tt)
                else:
                    mod.draw(ctx, W, H, tt, preset=pr)
                times.append((time.perf_counter() - t0) * 1000)
                last = surf
        if png and last is not None:
            os.makedirs(os.path.dirname(png), exist_ok=True)
            last.write_to_png(png)
        warm = sorted(times)[: max(1, len(times) - len(presets))]   # bỏ lần vẽ đầu (dựng bộ nhớ đệm)
        return True, sum(warm) / len(warm), ""
    except Exception as e:                                  # noqa: BLE001
        return False, None, f"{type(e).__name__}: {e}"[:160]


# --------------------------------------------------------------- kiểm kê
class Need:
    __slots__ = ("film", "iid", "typ", "scenes", "sources", "notes", "sound_cap", "sound_how")

    def __init__(self, film, iid, typ):
        self.film, self.iid, self.typ = film, iid, typ
        self.scenes, self.sources, self.notes = set(), set(), set()
        self.sound_cap = self.sound_how = ""


def collect(bible, only=None):
    needs = {}
    meta = collections.defaultdict(lambda: {"battles": [], "issues": [], "limits": [], "roles": {}, "quan_linh": 0})

    def add(film, iid, typ, scene, source, note=""):
        key = (film, iid)
        n = needs.get(key)
        if n is None:
            n = needs[key] = Need(film, iid, typ)
        if scene:
            n.scenes.add(scene)
        n.sources.add(source)
        if note:
            n.notes.add(note)
        return n

    for kind, wid, film, d in works():
        if not film or (only and film not in only):
            continue
        m = meta[film]
        if kind == "battle":
            m["battles"].append(wid)
        m["issues"].extend(d.get("issues") or [])
        if d.get("historical_limits"):
            m["limits"].append(d["historical_limits"])
        for iid in d.get("asset_ids") or []:
            typ = {"NV": "character", "BC": "setting", "K": "kit"}.get(re.match(r"[A-Z]+", iid).group(0), None)
            if iid.startswith("CV"):
                typ = "vehicle" if bible.asset_kind(iid) == "props" else "animal"
            elif iid.startswith("V"):
                typ = "weapon_prop"
            add(film, iid, typ or "other", f"{wid}(asset_ids)", "asset_ids")
        for sc in d.get("scenes") or []:
            sid0 = str(sc.get("id"))
            sref = sid0 if sid0.startswith(wid + "-") else f"{wid}-{sid0}"
            if sc.get("setting"):
                add(film, sc["setting"], "setting", sref, "scene.setting")
            if sc.get("battle_ref"):
                m.setdefault("battle_refs", set()).add(sc["battle_ref"])
            for ln in sc.get("lines") or []:
                sp = ln.get("speaker") or ""
                if sp.startswith("NV"):
                    add(film, sp, "character", sref, "lines.speaker", "có thoại: cần bust + khẩu hình")
                elif sp == "Quân lính":
                    m["quan_linh"] += 1
                    add(film, "QC01", "generic_role", sref, "lines.speaker", "vai 'Quân lính' (không có mã NV)")
            vt, dt = visual_text(sc), dialogue_text(sc)
            for iid, typ, note, src in lex_hits(vt, dt):
                if iid == "MAP":
                    if src != "beats":
                        continue
                    iid = f"MAP_{wid}" if kind == "battle" else f"MAP_{film}"
                elif iid == "GFX_TIMELINE":
                    if src != "beats":
                        continue
                    iid = f"GFX_TL_{film}"
                elif iid == "GFX_CARD" and src != "beats":
                    continue
                add(film, iid, typ, sref, src, note)
            at = str(sc.get("audio_direction") or "")
            for rx, sid, cap, how in SOUND_LEX:
                if rx.search(at):
                    n = add(film, sid, "sound", sref, "audio_direction")
                    n.sound_cap, n.sound_how = cap, how
        dr = director_of(kind, wid)
        if dr:
            for rid, r in (dr.get("fictional_roles") or {}).items():
                m["roles"][rid] = r
                add(film, rid, "fictional_role", f"{wid}(director)", "director.fictional_roles",
                    f"{r.get('name')}: binding {r.get('binding')}, giọng {r.get('voice')}")
            for sc in dr.get("scenes") or []:
                sref = f"{wid}-{str(sc.get('id', '')).split('-')[-1]}"
                al = sc.get("audio_layers") or {}
                at = " ".join(str(al.get(k) or "") for k in ("music_and_ambience", "foley_sfx"))
                for rx, sid, cap, how in SOUND_LEX:
                    if rx.search(at):
                        n = add(film, sid, "sound", sref, "director.audio_layers")
                        n.sound_cap, n.sound_how = cap, how
                for vc in sc.get("voice_cues") or []:
                    if vc.get("cast_role"):
                        add(film, vc["cast_role"], "fictional_role", sref, "director.voice_cues")
        # trận: file engine
        if kind == "battle" and d.get("engine_file"):
            ep = os.path.join(ROOT, d["engine_file"])
            if os.path.exists(ep):
                e = json.load(open(ep, encoding="utf-8"))
                if e.get("setting"):
                    add(film, e["setting"], "setting", f"{wid}(engine)", "engine.setting")
                for g in e.get("groups") or []:
                    kid, unit = g.get("kit"), g.get("unit") or ""
                    if kid:
                        add(film, kid, "kit", f"{wid}(engine)", "engine.groups.kit")
                    if unit.startswith("NV"):
                        add(film, unit, "character", f"{wid}(engine)", "engine.groups.unit")
                    else:
                        a = bible.unit_asset(unit, bible.kits.get(kid) or {})
                        if a:
                            n = add(film, a, "vehicle" if bible.asset_kind(a) == "props" else "animal", f"{wid}(engine)",
                                    "engine.groups.unit", f"thân '{unit}' cho kit {kid}")
                if e.get("maps"):
                    add(film, f"MAP_{wid}", "map", f"{wid}(engine)", "engine.maps", "bản đồ có sẵn trong file trận engine")
            else:
                m["issues"].append(f"{wid}: thiếu file engine {d['engine_file']}")
    return needs, meta


def evaluate(bible, needs, meta, do_render=True, png=False):
    rendered = {}
    films_year = {k: film_year(v.get("nam")) for k, v in bible.films.items()}
    rows = []
    for (film, iid), n in sorted(needs.items(), key=lambda kv: (kv[0][0], kv[1].typ, kv[0][1])):
        exists, check_ok, detail, period, action = "no", "n/a", "", [], ""
        texts = meta[film]["issues"] + meta[film]["limits"]
        for s in sentences_mentioning(texts, iid):
            period.append("kịch bản: " + s)
        typ = n.typ
        if typ in ("character", "setting", "animal", "vehicle", "weapon_prop"):
            kind = bible.asset_kind(iid)
            path = os.path.join(ROOT, "engine", "assets", kind or "-", f"{iid}.py")
            exists = "yes" if kind and os.path.exists(path) else "no"
            pr = bible.progress.get(iid)
            if exists == "yes":
                ok_prog = bool(pr and pr.get("ok"))
                if do_render:
                    if iid not in rendered:
                        pp = os.path.join(PREV_DIR, f"{iid}.png") if png else None
                        rendered[iid] = smoke(bible, kind, iid, pp)
                    rok, ms, err = rendered[iid]
                else:
                    rok, ms, err = True, None, ""
                check_ok = "yes" if (ok_prog and rok) else "no"
                bits = []
                if pr:
                    sc = pr.get("scores") or {}
                    bits.append("asset_check " + ("đạt" if pr.get("ok") else "CHƯA ĐẠT") +
                                (f" (điểm thấp nhất {min(sc.values())}/10)" if sc else ""))
                else:
                    bits.append("chưa có kết quả asset_check")
                if do_render:
                    bits.append(f"dựng thử {ms:.0f} ms/lần vẽ" if rok else f"dựng thử LỖI: {err}")
                    if rok and ms and ms > 50:
                        bits.append("vượt 50 ms")
                vv = (bible.prov.get("_setting_variants") or {}).get(iid) if typ == "setting" else None
                if vv:
                    bits.append("biến thể: " + ", ".join(f"variant='{k}' ({v})" for k, v in vv.items()))
                detail = "; ".join(bits)
            # niên đại / phim gốc
            row = bible.chars.get(iid) or bible.settings.get(iid) or bible.animals.get(iid) or {}
            fs = films_of(row.get("phim"))
            if fs is not None and film not in fs:
                period.append(f"dùng ngoài phim gốc (Excel ghi {row.get('phim')}); kiểm trang phục/kiến trúc đúng thời kỳ")
            w = bible.weapons.get(iid)
            if w and not in_era(films_year.get(film), era_ranges(w.get("thoi_ky"))):
                period.append(f"SAI NIÊN ĐẠI? {iid} thuộc '{w.get('thoi_ky')}', phim {bible.films[film].get('nam')}")
            if typ == "weapon_prop":
                period.append("engine chưa gắn module V vào sprite (rig tự vẽ vũ khí theo unit); module V dùng cho cận cảnh đạo cụ")
            if exists == "no":
                action = "dựng mới bằng code (tools/claude_build_assets.py hoặc tay), giữ mã Excel"
            elif check_ok == "no":
                action = "sửa theo asset_check rồi kiểm lại (tools/asset_check.py preview/done)"
            elif any(p.startswith(("kịch bản", "SAI", "dùng ngoài")) for p in period):
                action = "dùng lại có điều kiện: đọc ghi chú niên đại"
            else:
                action = "dùng lại"
        elif typ == "kit":
            k = bible.kits.get(iid)
            exists = "yes" if k else "no"
            if k:
                okh, oks = k.get("mu") in bible.helmets, k.get("khien") in bible.shields
                check_ok = "yes" if okh and oks else "no"
                detail = f"kit dữ liệu: mũ {k.get('mu')} {'có' if okh else 'THIẾU'} trong rig, khiên {k.get('khien')} {'có' if oks else 'THIẾU'}"
                fs = films_of(k.get("phim"))
                if fs is not None and film not in fs:
                    period.append(f"kit dùng ngoài phim gốc (Excel ghi {k.get('phim')})")
            action = "dùng lại (rig vẽ theo kit)" if check_ok == "yes" else "bổ sung kiểu mũ/khiên vào rig"
            if any(p.startswith("kịch bản") for p in period):
                action = "dùng lại có điều kiện: đọc ghi chú niên đại"
        elif typ in ("prop_new", "generic_role"):
            pv = bible.prov.get(iid)
            kind = (pv or {}).get("kind")
            path = os.path.join(ROOT, "engine", "assets", kind or "-", f"{iid}.py")
            if pv and os.path.exists(path):
                exists = "yes (mã tạm)"
                if do_render:
                    if iid not in rendered:
                        pp = os.path.join(PREV_DIR, f"{iid}.png") if png else None
                        rendered[iid] = smoke(bible, kind, iid, pp)
                    rok, ms, err = rendered[iid]
                    check_ok = "yes" if rok and (ms or 0) <= 50 else "no"
                    detail = f"dựng thử {ms:.0f} ms/lần vẽ" if rok else f"dựng thử LỖI: {err}"
                action = "dùng mã tạm; chủ dự án cấp mã chính thức trong Excel rồi đổi tên file"
            else:
                label = iid.split(":", 1)[1] if iid.startswith("?") else (pv or {}).get("ten", iid)
                action = f"dựng mới bằng code: {label}; cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)"
                if typ == "generic_role":
                    action = "dựng vai quần chúng theo kit (bust + khẩu hình), cần mã trong Excel (sheet Vai_quan_chung)"
        elif typ == "map":
            pv = bible.prov.get(iid)
            if "engine.maps" in n.sources:
                exists, check_ok = "yes (engine)", "n/a"
                action = "dùng bản đồ engine; đối chiếu lời dặn kịch bản (không vẽ dàn trận chi tiết nếu kịch bản cấm)"
            elif pv and os.path.exists(os.path.join(ROOT, "engine", "assets", pv.get("kind", "-"), f"{iid}.py")):
                exists = "yes (mã tạm)"
                if do_render:
                    if iid not in rendered:
                        pp = os.path.join(PREV_DIR, f"{iid}.png") if png else None
                        rendered[iid] = smoke_draw(pv.get("kind"), iid, pp)
                    rok, ms, err = rendered[iid]
                    check_ok = "yes" if rok and (ms or 0) <= 50 else "no"
                    detail = f"vẽ thử {ms:.0f} ms/lần (1280×720)" if rok else f"vẽ thử LỖI: {err}"
                action = "dùng MAP_P13.draw (giấy cũ + biển) hoặc spec() cho hud.tactical_map; mã tạm"
            else:
                action = "viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại"
        elif typ == "graphic" and iid == "GFX_CARD":
            exists, check_ok = "yes (engine/hud)", "n/a"
            action = "dùng hud.caption / hud.title_card (thẻ chữ); chỉ ghi chữ có nguồn"
        elif typ == "graphic":
            pv = bible.prov.get(iid)
            if pv and os.path.exists(os.path.join(ROOT, "engine", "assets", pv.get("kind", "-"), f"{iid}.py")):
                exists = "yes (mã tạm)"
                if do_render:
                    if iid not in rendered:
                        pp = os.path.join(PREV_DIR, f"{iid}.png") if png else None
                        rendered[iid] = smoke_draw(pv.get("kind"), iid, pp)
                    rok, ms, err = rendered[iid]
                    check_ok = "yes" if rok and (ms or 0) <= 50 else "no"
                    detail = f"vẽ thử {ms:.0f} ms/lần (1280×720)" if rok else f"vẽ thử LỖI: {err}"
                action = "dùng đồ họa trục năm (preset hoặc events=...); mã tạm"
            else:
                action = "đồ họa trục năm/dòng thời gian: thêm vào HUD (engine/hud.py chưa có hàm timeline)"
        elif typ == "sound":
            exists = {"yes": "yes", "partial": "partial", "no": "no"}[n.sound_cap]
            check_ok = "n/a"
            detail = n.sound_how
            action = {"yes": "tổng hợp được bằng engine/audio.py",
                      "partial": "gần đúng bằng engine/audio.py; nên thêm synth riêng",
                      "no": "thiếu: viết synth mới (CPU) hoặc mẫu CC0 có ghi nguồn"}[n.sound_cap]
        elif typ == "fictional_role":
            pv = bible.prov.get(iid)
            path = os.path.join(ROOT, "engine", "assets", "characters", f"{iid}.py")
            if pv and os.path.exists(path):
                exists = "yes (mã tạm, hình)"
                if do_render:
                    if iid not in rendered:
                        pp = os.path.join(PREV_DIR, f"{iid}.png") if png else None
                        rendered[iid] = smoke(bible, "characters", iid, pp)
                    rok, ms, err = rendered[iid]
                    check_ok = "yes" if rok and (ms or 0) <= 50 else "no"
                    detail = f"dựng thử {ms:.0f} ms/lần vẽ" if rok else f"dựng thử LỖI: {err}"
                action = ("hình vai đã có (mã tạm = cast_role); engine cần gắn cast_role → Actor; "
                          "giọng vai vẫn chờ chốt (binding PENDING), không dùng giọng MC")
            else:
                exists, check_ok = "no", "n/a"
                action = "chờ chốt nhân vật và giọng vai (binding PENDING); không dùng giọng MC"
        notes = sorted(n.notes)
        period_note = " | ".join(dict.fromkeys(period + [x for x in notes if x]))
        rows.append({
            "film_id": film, "asset_id": iid, "type": typ,
            "needed_by_scenes": ";".join(sorted(n.scenes)),
            "exists": exists, "check_ok": check_ok, "period_ok_note": period_note, "action": action,
            "name": bible.name(iid) or (iid.split(":", 1)[1] if iid.startswith("?") else ""),
            "sources": ";".join(sorted(n.sources)), "check_detail": detail,
        })
    return rows


# --------------------------------------------------------------- xuất
COLS = ["film_id", "asset_id", "type", "needed_by_scenes", "exists", "check_ok", "period_ok_note", "action",
        "name", "sources", "check_detail"]
TYPE_VI = {"character": "nhân vật", "setting": "bối cảnh", "kit": "quân phục/kit", "animal": "con vật",
           "vehicle": "phương tiện", "weapon_prop": "vũ khí/đạo cụ có mã", "prop_new": "đạo cụ chưa có mã",
           "generic_role": "vai quần chúng", "map": "bản đồ", "graphic": "đồ họa", "sound": "âm thanh",
           "fictional_role": "vai hư cấu chưa chốt", "other": "khác"}


def is_have(r):
    return str(r["exists"]).startswith("yes")


def write_csv(rows):
    os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
    with open(OUT_CSV, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        for r in rows:
            w.writerow(r)


def stats(rows):
    vis = [r for r in rows if r["type"] != "sound"]
    uniq = {}
    for r in vis:
        u = uniq.setdefault(r["asset_id"], {"have": is_have(r), "ok": r["check_ok"] == "yes", "type": r["type"], "films": set()})
        u["films"].add(r["film_id"])
    return {
        "rows": len(vis),
        "rows_have": sum(1 for r in vis if is_have(r)),
        "rows_ok": sum(1 for r in vis if is_have(r) and r["check_ok"] in ("yes", "n/a")),
        "rows_missing": sum(1 for r in vis if not is_have(r)),
        "uniq": len(uniq),
        "uniq_have": sum(1 for u in uniq.values() if u["have"]),
        "uniq_ok": sum(1 for u in uniq.values() if u["have"] and u["ok"]),
        "uniq_missing": sum(1 for u in uniq.values() if not u["have"]),
        "uniq_map": uniq,
    }


def write_md(rows, meta, bible, args):
    st = stats(rows)
    by_film = collections.defaultdict(list)
    for r in rows:
        by_film[r["film_id"]].append(r)
    snd = [r for r in rows if r["type"] == "sound"]
    snd_u = collections.defaultdict(lambda: {"cap": "", "films": set(), "how": ""})
    for r in snd:
        s = snd_u[r["asset_id"]]
        s["cap"], s["how"] = r["exists"], r["check_detail"]
        s["films"].add(r["film_id"])
    L = []
    A = L.append
    A("# Kiểm kê tài sản 50 phim (ASSET_GAP)")
    A("")
    A("Tạo tự động bằng `nice -n 10 python tools/asset_inventory.py`" + (" (không dựng thử)" if args.no_render else "")
      + ". Bảng đầy đủ: `docs/production/ASSET_GAP.csv`. Không sửa tay file này; sửa kịch bản/Excel/tài sản rồi chạy lại.")
    A("")
    A("Cách đọc: *có* = có file `engine/assets/<loại>/<ID>.py` (kit: có trong `data/kits.json` và rig vẽ được mũ/khiên); "
      "*đạt* = `bible/assets_progress.json` ghi đạt **và** dựng thử bảng xem trước không lỗi. Đạo cụ thường ngày được "
      "nhận diện bằng từ khóa trong beats/beat_timeline/camera/light (và thoại nếu chỉ được nhắc tới), nên có thể có vài "
      "dòng thừa/thiếu: coi cột `needed_by_scenes` để kiểm. Mã `DCxx`, `QCxx`, `MAP_…`, `GFX_TL_…` là **mã tạm** "
      "(xem `engine/assets/provisional.json`), cần chủ dự án cấp mã chính thức trong Excel.")
    A("")
    A("## Tổng quan")
    A("")
    A("| Chỉ số | Theo dòng (phim × tài sản) | Theo tài sản duy nhất |")
    A("|---|---:|---:|")
    A(f"| Cần (không tính âm thanh) | {st['rows']} | {st['uniq']} |")
    A(f"| Đã có | {st['rows_have']} | {st['uniq_have']} |")
    A(f"| Đã có và đạt kiểm tra | {st['rows_ok']} | {st['uniq_ok']} |")
    A(f"| Còn thiếu | {st['rows_missing']} | {st['uniq_missing']} |")
    A("")
    bytype = collections.Counter()
    miss_t = collections.Counter()
    for iid, u in st["uniq_map"].items():
        bytype[u["type"]] += 1
        if not u["have"]:
            miss_t[u["type"]] += 1
    A("| Loại | Cần (duy nhất) | Thiếu |")
    A("|---|---:|---:|")
    for t, c in bytype.most_common():
        A(f"| {TYPE_VI.get(t, t)} | {c} | {miss_t.get(t, 0)} |")
    A("")
    notok = sorted(i for i, u in st["uniq_map"].items() if u["have"] and not u["ok"] and u["type"] in ("character", "setting", "animal", "vehicle", "weapon_prop", "kit"))
    if notok:
        A("Tài sản có file nhưng **chưa đạt** kiểm tra (cần sửa trước khi dùng): " + ", ".join(notok) + ".")
        A("")
    # đạo cụ thiếu xuyên phim
    miss = collections.Counter()
    miss_name = {}
    for r in rows:
        if r["type"] in ("prop_new", "map", "graphic", "generic_role", "fictional_role") and not is_have(r):
            miss[r["asset_id"]] += 1
            miss_name[r["asset_id"]] = r["name"]
    if miss:
        A("### Tài sản thiếu xuất hiện ở nhiều phim")
        A("")
        A("| Mã | Tên | Số phim |")
        A("|---|---|---:|")
        for iid, c in miss.most_common(25):
            A(f"| `{iid}` | {miss_name.get(iid, '')} | {c} |")
        A("")
    ql = sum(m["quan_linh"] for m in meta.values())
    A(f"Vai \"Quân lính\" (không có mã NV) có **{ql}** câu thoại trong các phim/trận → cần vai quần chúng `QC01` dựng theo kit.")
    A("")
    A("### Âm thanh theo `audio_direction` và `audio_layers`")
    A("")
    A("Khả năng của `engine/audio.py` (CPU, không API): **có** = có hàm tổng hợp; **một phần** = gần đúng; **chưa** = cần synth mới hoặc mẫu CC0 có ghi nguồn.")
    A("")
    A("| Mã âm thanh | Khả năng | Số phim | Cách làm / thiếu gì |")
    A("|---|---|---:|---|")
    capvi = {"yes": "có", "partial": "một phần", "no": "chưa"}
    for sid, s in sorted(snd_u.items(), key=lambda kv: ({"no": 0, "partial": 1, "yes": 2}[kv[1]["cap"]], -len(kv[1]["films"]))):
        A(f"| `{sid}` | {capvi[s['cap']]} | {len(s['films'])} | {s['how']} |")
    A("")
    A("## Theo từng phim")
    A("")
    for film in sorted(by_film):
        fr = by_film[film]
        f = bible.films.get(film, {})
        m = meta[film]
        vis = [r for r in fr if r["type"] != "sound"]
        have = [r for r in vis if is_have(r) and r["check_ok"] in ("yes", "n/a") and r["action"].startswith("dùng lại") and "điều kiện" not in r["action"]]
        cond = [r for r in vis if is_have(r) and "điều kiện" in r["action"]]
        bad = [r for r in vis if is_have(r) and r["check_ok"] == "no"]
        missing = [r for r in vis if not is_have(r)]
        listed = {id(r) for r in have + cond + bad + missing}
        other = [r for r in vis if id(r) not in listed]      # mã tạm đã dựng, đồ của engine (bản đồ/thẻ chữ)
        A(f"### {film} — {f.get('ten', '')} ({f.get('nam', '')}, {f.get('phut', '?')} phút)")
        A("")
        bt = ", ".join(sorted(set(m["battles"])))
        A(f"Trận gắn vào phim: {bt or 'không'}. Tài sản cần: {len(vis)}; dùng lại ngay: {len(have)}; dùng có điều kiện: {len(cond)}; "
          f"mã tạm/engine: {len(other)}; có nhưng chưa đạt: {len(bad)}; thiếu: {len(missing)}.")
        A("")
        if have:
            A("- **Dùng lại:** " + ", ".join(f"`{r['asset_id']}`" for r in have))
        if cond:
            A("- **Dùng có điều kiện (niên đại/ước lệ):**")
            for r in cond:
                note = r["period_ok_note"]
                note = note if len(note) < 260 else note[:257] + "…"
                A(f"  - `{r['asset_id']}` {r['name']}: {note}")
        if other:
            A("- **Mã tạm đã dựng / do engine vẽ:** " + ", ".join(
                f"`{r['asset_id']}`" + (f" ({r['check_detail']})" if r["check_detail"] else "") for r in other))
        if bad:
            A("- **Có nhưng chưa đạt kiểm tra:** " + "; ".join(f"`{r['asset_id']}` ({r['check_detail']})" for r in bad))
        if missing:
            A("- **Thiếu:**")
            for r in missing:
                sc = r["needed_by_scenes"].split(";")
                scs = ", ".join(sc[:6]) + (f" … (+{len(sc) - 6})" if len(sc) > 6 else "")
                A(f"  - `{r['asset_id']}` {r['name']} [{TYPE_VI.get(r['type'], r['type'])}] — cảnh {scs}. {r['action']}")
        s_no = sorted({r["asset_id"] for r in fr if r["type"] == "sound" and r["exists"] == "no"})
        s_pa = sorted({r["asset_id"] for r in fr if r["type"] == "sound" and r["exists"] == "partial"})
        s_ok = sorted({r["asset_id"] for r in fr if r["type"] == "sound" and r["exists"] == "yes"})
        if s_ok or s_pa or s_no:
            A(f"- **Âm thanh:** có: {', '.join(s_ok) or '—'}; một phần: {', '.join(s_pa) or '—'}; chưa có: {', '.join(s_no) or '—'}.")
        A("")
    os.makedirs(os.path.dirname(OUT_MD), exist_ok=True)
    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    return st


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--no-render", action="store_true")
    ap.add_argument("--png", action="store_true")
    ap.add_argument("--films", default="")
    args = ap.parse_args()
    only = set(x.strip() for x in args.films.split(",") if x.strip()) or None
    if args.png:
        os.makedirs(PREV_DIR, exist_ok=True)
    bible = Bible()
    needs, meta = collect(bible, only)
    rows = evaluate(bible, needs, meta, do_render=not args.no_render, png=args.png)
    write_csv(rows)
    st = write_md(rows, meta, bible, args)
    print(f"{len(rows)} dòng -> {os.path.relpath(OUT_CSV, ROOT)}, {os.path.relpath(OUT_MD, ROOT)}")
    print(f"Tài sản (không tính âm thanh): cần {st['uniq']} duy nhất / {st['rows']} dòng; có {st['uniq_have']}; "
          f"có và đạt {st['uniq_ok']}; thiếu {st['uniq_missing']}")


if __name__ == "__main__":
    main()

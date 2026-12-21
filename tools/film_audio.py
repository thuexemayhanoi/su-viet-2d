# -*- coding: utf-8 -*-
"""Âm thanh cho bộ ráp phim (tools/film_build.py): trộn từng đoạn (segment) rồi nối, master −14 LUFS / ≤ −1,5 dBTP.

Dùng lại các hàm tổng hợp của engine/audio.py (Bus, s_clash, s_whoosh, s_shot, s_cannon, s_splash, s_thud, s_elephant,
s_horn, s_gallop, s_drum, bed_from, pentatonic_pad, bp/lp/hp, noise, movavg) – không sửa engine/audio.py.
Phần đọc nhật ký trận (event log) chép theo logic engine/audio.cmd_mix, đổi sang mốc thời gian của từng đoạn.

Vì phim dài 35–60 phút, không giữ cả phim trong RAM: mỗi đoạn trộn ra một WAV float (có đuôi 0,5 s để hòa nền sang
đoạn sau), rồi ghép tuần tự bằng soundfile; loudnorm hai lượt và đo đỉnh trên AAC cuối bằng ffmpeg.
"""
import functools
import json
import os
import re
import subprocess
import sys
import unicodedata

import numpy as np
import soundfile as sf
from scipy.signal import butter, resample_poly, sosfiltfilt

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from engine import audio as EA  # noqa: E402
TOOLS = os.path.dirname(os.path.abspath(__file__))
if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)
import film_foley as FF  # noqa: E402

SR = EA.SR
XF = 0.5                     # giây đuôi nền hòa sang đoạn sau
QA_SR = 16000                # rãnh giọng riêng (mono) để QA phụ đề
AUDIO_VERSION = "film_audio/2"   # /2: foley + nền mới (film_foley), bảng từ khóa
AI_LABEL = "Giọng đọc tạo bằng AI (VieNeu-TTS)"
PRE_CHAIN = "acompressor=threshold=-20dB:ratio=3:attack=5:release=150:makeup=2,alimiter=limit=0.5:attack=1:release=60:level=false,"
WATER = ("river", "river_estuary", "sea", "swamp")


def db(x):
    return 10 ** (x / 20.0)


def rms_db(x, gate=-60.0):
    x = np.asarray(x, np.float64)
    if x.size == 0:
        return -120.0
    k = max(1, int(0.02 * SR))
    m = len(x) // k
    if m == 0:
        return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
    fr = np.sqrt(np.mean(x[: m * k].reshape(m, k) ** 2, axis=1) + 1e-20)
    act = fr[20 * np.log10(fr) > gate]
    if act.size == 0:
        return -120.0
    return float(20 * np.log10(np.sqrt(np.mean(act ** 2)) + 1e-12))


def norm_to(x, target_db, gate=-60.0):
    r = rms_db(x, gate)
    if r < -100:
        return x
    return x * db(target_db - r)


# ======================================================================= hướng âm thanh cảnh
# Bảng từ khóa: hướng âm thanh (audio_direction) -> lớp tiếng. Mỗi dòng:
#   (mã âm thanh, khóa lớp, biến thể, từ/cụm có dấu, cụm không dấu an toàn)
# Khớp nguyên từ (không khớp "sáo" khi tìm "áo"), không phân biệt hoa thường, chuẩn NFC.
# Cụm không dấu chỉ khớp khi chính đoạn chữ đó viết không dấu (để "bắt"/"bát", "trẻ"/"tre" không lẫn); từ không dấu
# mơ hồ (bat, tre, la, mua, vai, but, tho, go, dan…) chỉ khớp trong cụm dài hơn ("tieng bat", "hoi tho"…).
# Phủ định theo vế câu (ngăn bởi , ; . ! ? : và "nhưng", "rồi"): "không/tránh/chưa/bỏ/đừng/chẳng" đứng trước từ khóa,
# cách tối đa 3 từ -> bỏ lớp đó ("không tiếng chim", "tránh trống chiến trận"). "không gian/khí/lời" không tính là phủ định.
# Khóa water/wind/fire/crowd/room/drum là các lớp cũ của film_audio (giữ nguyên ý nghĩa, nay khớp nguyên từ).
SOUND_KEYWORDS = (
    # --- lớp cũ (nền) ---
    ("AMB:nuoc", "water", "nuoc", ("nước", "sông", "sóng", "mái chèo", "thủy triều", "biển", "triều", "suối", "thác",
                                   "vỗ nước", "đầm", "vỗ mạn"),
     ("tieng nuoc", "song nuoc", "nuoc chay", "thuy trieu", "song bien", "tieng song")),
    ("AMB:gio", "wind", "gio", ("gió",), ("tieng gio", "gio thoi", "gio nhe", "gio nui", "gio song", "gio qua", "gio lon",
                                         "gio dem", "gio bien")),
    ("AMB:lua", "fire", "lua", ("lửa", "củi", "đuốc", "bếp lửa", "lò rèn", "than hồng", "bấc đèn", "bập bùng"),
     ("tieng lua", "bep lua", "bap bung")),
    ("AMB:dam_dong", "crowd", "nguoi", ("đám đông", "chợ", "dân làng", "reo", "hò", "quân reo", "ồn", "ồn ào", "phố",
                                        "tiếng người", "tiếng dân", "dân xa", "sinh hoạt", "xì xào", "rì rầm",
                                        "người qua lại"),
     ("dam dong", "tieng cho", "tieng nguoi", "on ao", "tieng pho", "xi xao")),
    ("AMB:phong", "room", "phong", ("âm phòng", "trong phòng", "gian phòng", "căn phòng", "trong nhà", "gian nhà",
                                   "không gian gỗ", "điện thờ"), ("am phong", "trong nha")),
    ("SFX:trong", "drum", "tran", ("trống", "tiếng trống", "trống trận", "trống mộc", "trống trầm"),
     ("tieng trong", "trong tran", "trong da")),
    # --- foley mới ---
    ("SFX:bat", "bat", "cham", ("bát", "chén", "đĩa", "gốm", "sành", "chum", "bát sành", "chén sành", "đồ gốm",
                                "bình gốm", "đồ đất", "bát Tràng", "tiếng bát", "tiếng chén", "chén trà", "ấm trà",
                                "ấm đất", "ấm nước"),
     ("tieng bat", "bat gom", "bat sanh", "tieng chen", "chen gom", "tieng gom", "am gom", "do gom", "dia gom",
      "chen tra", "am tra")),
    ("SFX:bat", "bat", "go", ("bát gỗ", "chén gỗ", "bát tre", "gáo dừa", "bát mộc"), ("bat go", "chen go")),
    ("SFX:bat", "bat", "dong", ("đồng chạm", "tiếng đồng", "bát đồng", "mâm đồng", "kim loại chạm", "kim khí chạm"),
     ("dong cham",)),
    ("SFX:bat", "bat", "rot", ("rót", "rót nước", "nước rót", "bát nước", "chén nước", "bầu nước", "nước trong bát",
                               "múc nước"), ("rot nuoc", "nuoc rot", "bat nuoc", "chen nuoc")),
    ("SFX:bat", "bat", "dat", ("chén đặt", "bát đặt", "đặt bát", "đặt chén"), ("dat chen", "dat bat")),
    ("SFX:but", "but", "viet", ("bút", "bút trên giấy", "nét bút trên giấy", "nét bút", "đầu bút", "ngòi bút", "bút lông", "mực", "nghiên mực", "tiếng viết",
                                "viết chữ", "ngồi viết", "viết thư", "mài mực"),
     ("tieng but", "net but", "but long", "but tren giay", "dau but", "ngoi but", "mai muc")),
    ("SFX:but", "but", "giay", ("giấy", "tiếng giấy", "âm giấy", "giấy sột soạt", "lá thư", "tờ thư", "phong thư",
                                "văn bản", "sổ sách", "thẻ giấy", "giấy tờ", "tờ sớ", "chiếu thư", "bản đồ giấy"),
     ("tieng giay", "am giay", "to giay", "giay sot soat", "giay to", "the giay")),
    ("SFX:but", "but", "lat", ("lật trang", "giấy lật", "lật giấy", "trang giấy", "trang sách", "lật sách", "lật sổ",
                               "giở trang", "giở sách", "cuốn sách"), ("lat trang", "lat giay", "giay lat", "trang giay",
                                                                       "trang sach", "lat sach")),
    ("SFX:but", "but", "gap", ("giấy gấp", "gấp giấy", "gấp thư", "cuộn giấy", "mở cuộn", "cuộn thư", "trải giấy"),
     ("giay gap", "gap giay", "cuon giay")),
    ("SFX:chieng", "chieng", "chieng", ("chiêng", "cồng", "cồng chiêng", "tiếng chiêng", "tiếng cồng"),
     ("tieng chieng", "cong chieng", "tieng cong")),
    ("SFX:chieng", "chieng", "chuong", ("chuông", "chuông chùa", "chuông đồng", "chuông lớn", "hồng chung",
                                        "tiếng chuông"), ("tieng chuong", "chuong chua")),
    ("SFX:chieng", "chieng", "chuong_nho", ("chuông nhỏ", "chuông chợ", "chuông gió", "chuông mộc", "chuông nhẹ",
                                            "chuông tay", "lục lạc", "chuông rất nhẹ"), ("chuong nho", "chuong gio")),
    ("SFX:trong_le", "trong_le", "le", ("trống lễ", "trống nghi lễ", "trống tế", "trống đình", "trống chùa"),
     ("trong nghi le",)),
    ("SFX:trong_le", "trong_le", "dong", ("trống đồng",), ()),
    ("SFX:chim", "chim", "ngay", ("chim", "tiếng chim", "chim hót", "chim chóc", "chim rừng", "chim sẻ", "chim non",
                                  "đàn chim", "chim kêu", "chim ríu rít", "quạ", "tiếng quạ"),
     ("tieng chim", "chim hot", "chim rung", "chim keu", "dan chim")),
    ("SFX:chim", "chim", "sang", ("chim sáng", "bình minh", "rạng đông", "ban mai", "sáng sớm", "hừng đông",
                                  "chim buổi sáng"), ("binh minh", "rang dong", "ban mai", "sang som")),
    ("SFX:chim", "chim", "song", ("chim nước", "cò", "vạc", "le le", "bói cá", "chim sông", "diệc", "cò trắng",
                                  "chim đầm", "đàn cò", "sếu"), ("chim nuoc", "chim song", "co trang", "le le",
                                                                "boi ca")),
    ("SFX:chim", "chim", "xa", ("chim xa", "vài tiếng chim", "một tiếng chim", "chim thưa", "chim lẻ"),
     ("chim xa",)),
    ("SFX:chim", "chim", "cu", ("cu gáy", "chim cu", "tiếng cu", "chim gáy"), ("cu gay", "chim cu")),
    ("SFX:hoi_tho", "hoi_tho", "nhe", ("thở", "hơi thở", "tiếng thở", "thở nhẹ", "hít thở", "nhịp thở", "thở đều",
                                       "lấy hơi"), ("hoi tho", "tieng tho", "tho nhe", "hit tho", "nhip tho")),
    ("SFX:hoi_tho", "hoi_tho", "dai", ("thở dài", "tiếng thở dài", "thở ra", "buông hơi"), ("tho dai",)),
    ("SFX:hoi_tho", "hoi_tho", "gap", ("thở gấp", "thở dốc", "hổn hển", "hơi thở gấp", "thở mạnh"),
     ("tho gap", "tho doc", "hon hen")),
    ("SFX:tre", "tre", "tre", ("tre", "tiếng tre", "âm tre", "cây tre", "lũy tre", "ống tre", "cành tre", "tre cọ",
                               "dây tre", "dao chạm tre"),
     ("tieng tre", "am tre", "cay tre", "luy tre", "ong tre", "canh tre")),
    ("SFX:tre", "tre", "keo", ("tre kẽo kẹt", "đòn gánh", "gánh", "quang gánh", "gánh tre", "võng", "cầu tre",
                               "chõng tre", "giường tre", "dây thừng", "thừng chão", "dây thừng cọ"),
     ("tre keo ket", "don ganh", "quang ganh", "ganh tre", "cau tre")),
    ("SFX:tre", "tre", "go", ("gõ tre", "thẻ tre", "phách", "sênh", "ống bương", "mõ tre"),
     ("go tre", "the tre", "mo tre")),
    ("SFX:tre", "tre", "dan", ("đan", "đan tre", "đan lát", "nan", "nan tre", "nan đan", "sợi đan", "giỏ", "giỏ tre",
                               "thúng", "rổ", "rá", "gùi", "sọt", "nong", "nia", "quai giỏ", "chiếu cói", "nan chiếu",
                               "tấm chiếu", "trải chiếu", "mành", "lồng tre", "sợi", "tiếng sợi", "kéo sợi",
                               "khung cửi", "dệt", "đồ tre", "đồ dùng tre"),
     ("dan tre", "dan lat", "nan tre", "nan dan", "gio tre", "soi dan", "quai gio", "chieu coi", "nan chieu")),
    ("SFX:tre", "tre_nhac", "nhac", ("nhạc tre", "đàn tre", "âm tre mềm", "tre mềm", "đàn t'rưng", "đàn trưng",
                                    "nhạc gõ tre"), ("nhac tre", "tre mem", "dan trung")),
    ("SFX:vai", "vai", "vai", ("vải", "tiếng vải", "âm vải", "áo", "tà áo", "vạt áo", "khăn", "xiêm", "rèm", "lụa",
                               "vải sột soạt", "áo tơi", "màn vải", "màn che", "áo giáp vải", "chăn", "vải vóc"),
     ("tieng vai", "am vai", "vai sot soat", "ta ao", "vat ao", "tieng ao")),
    ("SFX:vai", "vai", "co", ("cờ", "lá cờ", "vải cờ", "cờ bay", "phần phật", "cờ phướn", "phướn", "buồm", "cánh buồm",
                              "lọng", "tàn lọng"), ("la co", "vai co", "co bay", "phan phat", "canh buom")),
    ("SFX:go", "go", "go", ("gỗ", "tiếng gỗ", "gỗ chạm", "gõ", "gõ gỗ", "gõ bàn", "gõ cửa", "cột gỗ", "mâm gỗ",
                            "bàn gỗ", "hòm gỗ", "rương", "gỗ chạm nhẹ", "âm mộc", "mộc âm", "chạm gỗ", "búa",
                            "đóng cọc", "gỗ va", "chạm bàn"),
     ("tieng go", "go cham", "go ban", "go cua", "cham go", "am moc")),
    ("SFX:go", "go", "keo", ("kẽo kẹt", "cót két", "gỗ kẽo kẹt", "gỗ cọ", "mái gỗ", "sàn gỗ", "ván", "cọt kẹt",
                             "thuyền gỗ"), ("keo ket", "cot ket", "san go", "thuyen go")),
    ("SFX:go", "go", "cua", ("tiếng cửa", "cửa gỗ", "cánh cửa", "mở cửa", "đóng cửa", "cổng gỗ", "cổng", "then cửa",
                             "cửa kẽo kẹt", "cửa thành"), ("tieng cua", "cua go", "mo cua", "canh cua", "cong go")),
    ("SFX:go", "go", "cha", ("chà gỗ", "bào gỗ", "quét", "chổi", "cưa", "tiếng cưa", "đẽo"),
     ("cha go", "bao go", "tieng cua go")),
    ("SFX:go", "go", "mo", ("mõ", "mõ mộc", "tiếng mõ", "mõ gỗ"), ("tieng mo", "mo moc")),
    ("SFX:buoc", "buoc", "dat", ("tiếng chân", "bước chân", "tiếng bước", "chân người", "bước đi", "chân trần",
                                 "bước chân đất", "tiếng bước chân", "chân trên đất", "bước chậm", "bước nhẹ",
                                 "giẫm đất", "chân", "chân ngoài sân", "bước chân ngoài sân"),
     ("tieng chan", "buoc chan", "tieng buoc", "chan nguoi")),
    ("SFX:buoc", "buoc", "go", ("guốc", "bước trên sàn", "chân trên gỗ", "bước trên gỗ", "dép gỗ", "tiếng guốc"),
     ("tieng guoc",)),
    ("SFX:buoc", "buoc", "soi", ("sỏi", "chân trên sỏi", "bước trên đá", "đá sỏi", "đường đá", "bậc đá"),
     ("soi da", "bac da")),
    ("SFX:buoc", "buoc", "la", ("chân trên lá", "bước trên lá", "giẫm lá", "giẫm cỏ"), ()),
    ("SFX:mai_cheo", "mai_cheo", "gan", ("mái chèo", "chèo", "tiếng chèo", "chèo thuyền", "khua chèo", "bơi chèo",
                                         "nhịp chèo", "sào"), ("mai cheo", "tieng cheo", "cheo thuyen", "nhip cheo")),
    ("AMB:con_trung", "con_trung", "dem", ("côn trùng", "tiếng côn trùng", "dế", "ve", "ve sầu", "tiếng dế",
                                           "cào cào", "châu chấu", "muỗi vo ve"),
     ("con trung", "tieng de", "ve sau", "tieng con trung")),
    ("AMB:con_trung", "con_trung", "ech", ("ếch", "nhái", "ếch nhái", "cóc", "tiếng ếch", "ễnh ương"),
     ("ech nhai", "tieng ech")),
    ("AMB:con_trung", "con_trung", "nhe", ("âm đêm", "tiếng đêm", "đêm khuya", "đêm yên", "về đêm", "ban đêm",
                                           "đêm", "trời tối"), ("am dem", "ban dem", "dem khuya", "tieng dem")),
    ("AMB:mua", "mua", "vua", ("mưa", "tiếng mưa", "trời mưa", "mưa rơi"), ("tieng mua", "troi mua", "mua roi")),
    ("AMB:mua", "mua", "nho", ("mưa nhỏ", "mưa phùn", "mưa bụi", "mưa nhẹ", "mưa lất phất", "mưa thưa", "mưa xa"),
     ("mua nho", "mua phun", "mua bui", "mua nhe")),
    ("AMB:mua", "mua", "to", ("mưa to", "mưa lớn", "mưa rào", "mưa nặng hạt", "mưa xối", "giông", "bão", "mưa gió"),
     ("mua to", "mua lon", "mua rao")),
    ("AMB:mua", "mua", "giot", ("giọt", "giọt nước", "nhỏ giọt", "giọt mưa", "nước nhỏ giọt", "tí tách"),
     ("giot nuoc", "nho giot", "ti tach")),
    ("AMB:mua", "mua", "sam", ("sấm", "sấm xa", "tiếng sấm"), ("tieng sam", "sam xa")),
    ("AMB:la", "la", "la", ("lá", "tiếng lá", "lá cây", "lá xào xạc", "xào xạc", "gió qua lá", "cành lá", "lá rơi",
                            "cành cây", "rừng", "tán lá", "gió lá", "lá động"),
     ("tieng la cay", "la xao xac", "xao xac", "gio qua la", "la cay", "canh la", "tan la")),
    ("AMB:la", "la", "kho", ("lá khô", "lá giòn", "lá vụn", "lá mục"), ("la kho",)),
    ("AMB:la", "la", "lau", ("lau", "sậy", "lau sậy", "gió lau", "tiếng lau", "bông lau", "cói", "lác"),
     ("lau say", "gio lau", "tieng lau", "bong lau")),
    ("AMB:la", "la", "tre", ("tre xào xạc", "lá tre", "rặng tre", "bụi tre"), ("tre xao xac", "la tre", "bui tre")),
    ("AMB:la", "la", "co", ("cỏ", "gió thổi cỏ", "đồng cỏ", "cỏ may", "bãi cỏ"), ("gio thoi co", "dong co")),
    ("MUS:dan_day", "dan", "day", ("đàn", "đàn dây", "dây đàn", "nhạc dây", "dây trầm", "trầm dây", "dây mộc",
                                   "nền dây", "dây nhẹ", "tiếng đàn", "gảy", "nốt đàn", "nhịp dây", "dây đều",
                                   "dây thấp", "dây mềm", "âm đàn", "âm dây", "nốt dây", "dây ngân", "đàn ngân"),
     ("dan day", "nhac day", "day tram", "tieng dan", "day dan")),
    ("MUS:dan_day", "dan", "bau", ("đàn bầu", "độc huyền"), ("dan bau",)),
    ("MUS:dan_day", "dan", "tranh", ("đàn tranh", "đàn nguyệt", "đàn tỳ bà", "tỳ bà", "đàn đáy", "đàn tính",
                                     "đàn thập lục"), ("dan tranh", "dan nguyet", "ty ba")),
    ("MUS:sao_chu_de", "sao", "chu_de", ("chủ đề", "sáo chủ đề", "chủ đề sáo", "sáo mở chủ đề", "nhạc chủ đề",
                                         "nốt sáo", "ba nốt sáo", "hai nốt sáo"),
     ("chu de", "sao chu de", "nhac chu de")),
)

# cụm chặn theo khóa: khớp nằm trong các cụm này thì bỏ (nghĩa khác: "đất nước", "bát ngát", "đàn chim"…)
SOUND_EXCLUDE = {
    "water": ("đất nước", "nước ta", "nước nhà", "nhà nước", "việc nước", "mất nước", "cứu nước", "giữ nước",
              "dựng nước", "nước mắt", "nước việt", "nước nam", "nước đại việt", "nước láng giềng", "nước lớn",
              "nước nhỏ", "hai nước", "các nước", "nước ngoài", "nước cờ", "nước đi", "sông núi", "non sông"),
    "fire": ("tên lửa", "lửa giận"),
    "crowd": ("hò hẹn", "phố phường cũ"),
    "drum": ("gió trống", "trống trải", "trống rỗng", "khoảng trống", "trống vắng", "bỏ trống", "trống không",
             "trống dừng", "dừng trống", "trống tắt", "tắt trống", "trống im", "trống ngừng", "ngừng trống"),
    "bat": ("bát ngát", "bát nháo", "bát quái", "bát nàn", "bát âm", "sành sỏi", "đĩa bay"),
    "but": ("mực nước", "mực thước", "giấy phép"),
    "chieng": (),
    "chim": ("cò súng", "cò kè", "cò mồi", "cái vạc", "vạc dầu", "vạc đồng", "vạc lửa", "chim chuột"),
    "hoi_tho": ("khoảng thở", "nhường hơi thở", "chừa nhịp thở", "có khoảng thở", "nhạc thở", "hơi thở của nhạc",
                "thở than"),
    "tre": ("đan xen", "đan cài", "đan chéo", "gánh vác", "gánh nặng", "gánh chịu", "gánh hát", "nan giải",
            "tre già măng mọc", "võng lọng", "sợi dây liên kết", "sợi chỉ đỏ", "sợi dây"),
    "vai": ("cờ tướng", "đánh cờ", "bàn cờ", "quân cờ", "nước cờ", "áo giáp sắt", "lọng che"),
    "go": ("cổng trời", "gõ đầu", "cưa sừng", "quét sạch", "càn quét", "búa rìu dư luận"),
    "buoc": ("bước đi lịch sử", "bước ngoặt", "bước đường", "lê chân", "chân thành", "chân dung", "chân trời",
             "chân núi", "chân thật", "chân lý", "chân tướng", "chân thực", "chân chính", "chân thành", "chân tay",
             "chân thành", "chân đê", "chân thành", "chân móng", "chân tường", "chân rết", "chân giá"),
    "mai_cheo": ("hát chèo", "nhạc chèo", "điệu chèo", "chèo cổ", "chiếu chèo", "sân khấu chèo"),
    "con_trung": ("ngày đêm", "đêm ngày", "đêm trước", "qua đêm", "đêm hôm trước", "ve vẩy", "ve vãn"),
    "mua": ("mưa tên", "mưa đạn", "mưa giáo", "giọt nước mắt", "giọt máu", "bão táp", "mưa máu"),
    "la": ("lá cờ", "lá thư", "lá chắn", "lá số", "lá đơn", "lá bùa", "lá phổi", "lá gan", "lá sớ", "lá bài",
           "lá chắn thép", "rừng giáo", "rừng cờ", "rừng người", "rừng gươm", "lau nước mắt", "lau mồ hôi"),
    "dan": ("đàn chim", "đàn cò", "đàn trâu", "đàn voi", "đàn ngựa", "đàn cá", "đàn ông", "đàn bà", "đàn áp",
            "đàn tế", "đàn nam giao", "diễn đàn", "đàn em", "đàn anh", "đàn con", "đàn tre", "đàn trưng", "đàn t'rưng",
            "đàn đá"),
    "sao": (),
}
# khóa ngoài bị "nuốt" khi nằm trong cụm của khóa khác (bát gỗ không thêm lớp gỗ, trống đồng không thêm trống trận…)
SOUND_ABSORB = {
    "trong_le": ("drum",), "bat": ("water", "go", "tre"), "buoc": ("go", "la"), "chieng": ("crowd",),
    "mua": ("water",), "la": ("tre",), "tre": ("go",), "tre_nhac": ("tre", "dan"), "vai": ("la",),
    "but": ("la",), "chim": ("dan",), "go": ("tre",),
}
NEGATORS = ("không", "chẳng", "chưa", "tránh", "đừng", "bỏ", "khong")
NEG_NOT = ("gian", "khí", "lời", "ngừng", "dứt", "chỉ", "những")   # "không gian", "không khí", "không lời"…
CLAUSE_SPLIT = re.compile(r"[,;.!?:\n()\[\]–—]|(?<!\w)(?:nhưng|rồi|sau đó|nhung|roi)(?!\w)")
GAIN_MODS = (("rất nhẹ", -8.0), ("rất nhỏ", -8.0), ("rất mỏng", -8.0), ("rất xa", -8.0), ("rất thấp", -8.0),
             ("rất khẽ", -8.0), ("nhẹ", -4.0), ("nhỏ", -4.0), ("mỏng", -4.0), ("khẽ", -4.0), ("thấp", -3.0),
             ("tiết chế", -4.0), ("xa", -4.0), ("mờ", -4.0), ("nhỏ dần", -4.0), ("rõ", 2.0), ("to", 3.0),
             ("lớn", 3.0), ("mạnh", 3.0), ("dồn", 2.0), ("vang", 2.0))
RATE_MODS = (("rất thưa", 0.3), ("thưa", 0.5), ("lác đác", 0.5), ("ít", 0.6), ("chậm", 0.7), ("dày", 1.6),
             ("liên tục", 1.8), ("đều", 1.3), ("dồn", 1.5), ("ríu rít", 1.6), ("rộn", 1.5))
COUNT_MODS = (("một tiếng", 1), ("một lần", 1), ("một nhịp", 1), ("một nốt", 1), ("hai tiếng", 2), ("hai nhịp", 2),
              ("hai nốt", 2), ("ba tiếng", 3), ("ba nhịp", 3), ("ba nốt", 3), ("vài tiếng", 3), ("3 nốt", 3),
              ("2 nốt", 2), ("vài nốt", 3))
FAR_WORDS = ("xa", "rất xa", "vọng", "từ xa", "vọng lại")
MUSIC_OFF = ("im nhạc", "không nhạc", "tắt nhạc", "lặng nhạc")
# "không nhạc lúc/khi/trong/dưới… (lời)": nền nhạc vẫn tắt cả cảnh (luật cũ); riêng nốt sáo/đàn/tre được gọi đích danh
# thì chỉ đặt vào khoảng lặng lời.
MUSIC_OFF_QUALIFIED = re.compile(r"(?<!\w)(?:không|tắt|im|lặng) nhạc\s+(?:lúc|khi|trong|dưới|đè|lấp|sau)(?!\w)")
MUSIC_DUCK_DIALOG = ("nhạc ngừng", "âm nhạc ngừng", "ngừng nhạc", "nhạc rút", "nhạc dừng", "dừng nhạc", "nhạc nghỉ",
                     "nhạc lùi", "nhạc lui", "nhạc im", "nhạc sau thoại", "nhạc sau lời")
BED_DUCK_DIALOG = ("tắt nền", "hạ nền", "nền lùi", "nền im", "nền tắt")


def _nfc(text):
    return unicodedata.normalize("NFC", text or "").lower()


def _fold(s):
    """bỏ dấu, giữ nguyên độ dài (mỗi chữ NFC một ký tự) để vị trí khớp trùng với chuỗi gốc."""
    out = []
    for ch in s:
        if ch == "đ":
            out.append("d")
            continue
        base = "".join(c for c in unicodedata.normalize("NFD", ch) if not unicodedata.combining(c))
        out.append(base if len(base) == 1 else ch)
    return "".join(out)


def _wb(words):
    return _wb_cached(tuple(words))


@functools.lru_cache(maxsize=512)
def _wb_cached(words):
    ws = sorted({_nfc(w) for w in words if w}, key=len, reverse=True)
    return re.compile(r"(?<!\w)(?:" + "|".join(re.escape(w).replace(r"\ ", r"\s+") for w in ws) + r")(?!\w)") if ws else None


_ROWS = [(code, key, var, _wb(acc), _wb(asc), tuple(acc)) for code, key, var, acc, asc in SOUND_KEYWORDS]
_EXCL = {k: _wb(v) for k, v in SOUND_EXCLUDE.items()}
_NEG = re.compile(r"(?<!\w)(?:" + "|".join(NEGATORS) + r")(?!\w)(?!\s+(?:" + "|".join(NEG_NOT) + r")(?!\w))"
                  r"(?:\s+\S+){0,3}\s*$")


def _has_words(t, words):
    rx = _wb(words)
    if rx and rx.search(t):
        return True
    if t == _fold(t):                 # câu không dấu: so với dạng bỏ dấu của cụm ("khong nhac", "nhac ngung"…)
        rx = _wb([_fold(_nfc(w)) for w in words])
        return bool(rx and rx.search(t))
    return False


def _clauses(t):
    spans, a = [], 0
    for m in CLAUSE_SPLIT.finditer(t):
        spans.append((a, m.start()))
        a = m.end()
    spans.append((a, len(t)))
    return spans


def match_sounds(text):
    """tìm mọi từ khóa âm thanh trong một hướng âm thanh. Trả về danh sách khớp (đã bỏ cụm chặn, khớp lồng):
    {"code", "key", "variant", "kw", "start", "end", "clause": (a, b), "negated": bool}."""
    t = _nfc(text)
    f = _fold(t)
    plain = t == f                    # cả câu viết không dấu: chỉ dùng cụm không dấu an toàn ("tre", "la"… mơ hồ)
    found = []
    for code, key, var, rx_acc, rx_asc, _ in _ROWS:
        if rx_acc and not plain:
            for m in rx_acc.finditer(t):
                found.append({"code": code, "key": key, "variant": var, "kw": m.group(0), "start": m.start(),
                              "end": m.end()})
        if rx_asc:
            for m in rx_asc.finditer(f):
                if t[m.start():m.end()] == f[m.start():m.end()]:          # chính đoạn đó viết không dấu
                    found.append({"code": code, "key": key, "variant": var, "kw": m.group(0), "start": m.start(),
                                  "end": m.end()})
    excl = {}
    for k, rx in _EXCL.items():
        if rx:
            excl[k] = [(m.start(), m.end()) for m in rx.finditer(t)] + [(m.start(), m.end()) for m in rx.finditer(f)
                                                                         if t[m.start():m.end()] == f[m.start():m.end()]]
    found = [x for x in found if not any(a < x["end"] and x["start"] < b for a, b in excl.get(x["key"], ()))]
    keep = []
    for x in found:
        inner = False
        for y in found:
            if y is x or not (y["start"] <= x["start"] and x["end"] <= y["end"]):
                continue
            longer = (y["end"] - y["start"]) > (x["end"] - x["start"])
            if longer and (y["key"] == x["key"] or x["key"] in SOUND_ABSORB.get(y["key"], ())):
                inner = True
                break
        if not inner:
            keep.append(x)
    uniq = {}
    for x in keep:                                        # cùng khóa + biến thể + vị trí: giữ một
        uniq.setdefault((x["key"], x["variant"], x["start"], x["end"]), x)
    keep = sorted(uniq.values(), key=lambda x: (x["start"], x["key"], x["variant"]))
    clauses = _clauses(t)
    for x in keep:
        a, b = next(((a, b) for a, b in clauses if a <= x["start"] < max(b, a + 1)), (0, len(t)))
        x["clause"] = (a, b)
        x["negated"] = bool(_NEG.search(t[a:x["start"]]))
    return keep


def _mods(clause):
    """mức (dB), nhịp, số lần, xa/gần, trầm/thấp đọc từ vế câu chứa từ khóa."""
    def hits(table):
        out, used = [], []
        for w, v in sorted(table, key=lambda kv: -len(kv[0])):
            for m in re.finditer(r"(?<!\w)" + re.escape(w) + r"(?!\w)", clause):
                if not any(a <= m.start() and m.end() <= b for a, b in used):
                    used.append((m.start(), m.end()))
                    out.append(v)
        return out
    g = hits(GAIN_MODS)
    r = hits(RATE_MODS)
    c = hits(COUNT_MODS)
    return {"gain_db": float(np.clip(sum(g), -12.0, 4.0)), "rate": float(np.prod(r)) if r else 1.0,
            "count": int(min(c)) if c else None, "far": _has_words(clause, FAR_WORDS),
            "low": _has_words(clause, ("trầm", "thấp")), "dat": _has_words(clause, ("đặt", "đặt xuống")),
            "new": _has_words(clause, ("mới", "đổi tông", "đổi")),
            "small": _has_words(clause, ("nhỏ", "nhẹ", "mỏng", "khẽ", "chợ", "mộc", "tay"))}


def sound_cues(text, battle=False):
    """gom các khớp (không phủ định) thành lệnh cho từng lớp: {khóa: {"code", "variants", "gain_db", "rate",
    "count", "far", "low", "kw"}}. Lệnh lấy bổ ngữ ở vế câu của lần nhắc đầu tiên."""
    t = _nfc(text)
    cues = {}
    for x in match_sounds(text):
        if x["negated"]:
            continue
        a, b = x["clause"]
        c = cues.get(x["key"])
        if c is None:
            md = _mods(t[a:b])
            c = cues[x["key"]] = {"code": x["code"], "variants": [], "gain_db": md["gain_db"], "rate": md["rate"],
                                  "count": md["count"], "far": md["far"], "low": md["low"], "kw": [],
                                  "_dat": md["dat"], "_new": md["new"], "_small": md["small"]}
        if x["variant"] not in c["variants"]:
            c["variants"].append(x["variant"])
        if x["kw"] not in c["kw"]:
            c["kw"].append(x["kw"])
    for key, c in cues.items():                          # biến thể theo bổ ngữ
        v = c["variants"]
        if key == "chieng" and "chuong" in v and c.get("_small"):
            v[v.index("chuong")] = "chuong_nho"
        if key == "bat" and c.pop("_dat", False) and "dat" not in v:
            v.append("dat")
        if key == "tre" and "dan" in v and c.get("_dat"):
            v.append("gio_dat")
        if key == "chim" and c["far"] and "xa" not in v:
            v.append("xa")
        if key == "sao" and c.get("_new"):
            c["variant_alt"] = True
        c["variants"] = list(dict.fromkeys(v))
        for k in ("_dat", "_new", "_small"):
            c.pop(k, None)
    if battle:
        cues.pop("buoc", None)                           # bước chân trận đã có trong nhật ký sự kiện
    return cues


def ambience_spec(audio_direction, preset, battle=False):
    """hướng âm thanh + preset cảnh -> spec trộn (JSON được, lưu vào marker đoạn)."""
    t = _nfc(audio_direction)
    has = lambda *ws: _has_words(t, ws)
    cues = sound_cues(audio_direction, battle)
    base = {k: cues.pop(k) for k in ("water", "wind", "fire", "crowd", "room") if k in cues}
    spec = {
        "water": preset in WATER or "water" in base,
        "wind": "wind" in base or preset in ("mountain_pass", "steppe", "plain", "fortress", "sea"),
        "birds": "chim" in cues or preset in ("forest", "village"),
        "fire": "fire" in base or preset == "camp",
        "crowd": "crowd" in base or preset in ("city", "camp"),
        "crowd_db": -47.0 if ("crowd" in base and (base["crowd"]["far"] or base["crowd"]["rate"] < 1)) else -43.0,
        "room": preset in ("palace", "temple") or "room" in base,
        "drum": "drum" in cues,
        "music": not has(*MUSIC_OFF),
        "music_gaps_only": has(*MUSIC_OFF) and bool(MUSIC_OFF_QUALIFIED.search(t)),
        "music_duck_dialog": has(*MUSIC_DUCK_DIALOG),
        "bed_duck_dialog": has(*BED_DUCK_DIALOG),
        "music_level": -34.0 if has("thưa", "tiết chế", "nhỏ", "thấp", "rất nhẹ", "lặng") else
                       (-27.0 if has("dâng", "mạnh", "hùng", "lên cao") else -30.5),
        "battle": battle,
    }
    if battle:
        spec["music_level"] = min(spec["music_level"], -32.0)
    if "chim" not in cues and preset in ("forest", "village"):
        cues["chim"] = {"code": "SFX:chim", "variants": ["ngay"] + (["cu"] if preset == "village" else []),
                        "gain_db": -2.0, "rate": 1.0, "count": None, "far": False, "low": False,
                        "kw": ["preset:" + preset]}
    spec["foley"] = cues
    codes = {c["code"] for c in cues.values()} | {c["code"] for c in base.values()}
    for k, code in (("water", "AMB:nuoc"), ("wind", "AMB:gio"), ("fire", "AMB:lua"), ("crowd", "AMB:dam_dong"),
                    ("room", "AMB:phong")):
        if spec[k]:
            codes.add(code)
    if spec["music"]:
        codes.add("MUS:nen")
    spec["sounds"] = sorted(codes)
    return spec


def _rng(seed):
    return np.random.default_rng(int(seed) % (2 ** 32))


def ambience_layers(spec, n, seed):
    """nền không trận: nước, gió, lửa, tiếng người, phòng; trả về mảng stereo (n, 2) float32.
    Mỗi lớp một bộ sinh riêng (seed, tên lớp). Chim, mưa, lá, côn trùng: film_foley.render_foley."""
    tt = np.arange(n) / SR
    L = np.zeros(n); R = np.zeros(n)

    def add(sig, level_db, width=311):
        nonlocal L, R
        s = norm_to(sig, level_db, gate=-200)
        L += s; R += np.roll(s, width)
    if spec["water"]:
        rng = FF.layer_rng(seed, "water")
        add(EA.lp(rng.standard_normal(n), 700) * (1 + 0.4 * np.sin(2 * np.pi * 0.13 * tt + rng.uniform(0, 6))), -37)
        lap = EA.bp(rng.standard_normal(n), 300, 2200) * np.clip(np.sin(2 * np.pi * 0.21 * tt + rng.uniform(0, 6)), 0, 1) ** 3
        add(lap, -44, 97)
    if spec["wind"]:
        rng = FF.layer_rng(seed, "wind")
        add(EA.lp(rng.standard_normal(n), 350) * (1 + 0.5 * np.sin(2 * np.pi * 0.07 * tt + rng.uniform(0, 6))), -39, 523)
    if spec["room"]:
        rng = FF.layer_rng(seed, "room")
        add(EA.lp(rng.standard_normal(n), 180), -50)
    if spec["crowd"]:
        rng = FF.layer_rng(seed, "crowd")
        add(EA.bp(rng.standard_normal(n), 250, 1400) * (1 + 0.3 * np.sin(2 * np.pi * 0.37 * tt)),
            spec.get("crowd_db", -43.0), 701)
    if spec["fire"]:
        rng = FF.layer_rng(seed, "fire")
        c = np.zeros(n)
        idx = rng.integers(0, n, max(1, int(n / SR * 160)))
        c[idx] = rng.uniform(-1, 1, len(idx))
        add(EA.lp(EA.hp(c, 1500), 7000) + EA.lp(rng.standard_normal(n), 500) * 0.3, -44, 151)
    return np.stack([L, R], 1).astype(np.float32)


def music_layers(spec, n, seed, swell_in=1.5):
    """nhạc nền ngũ cung (engine/audio.pentatonic_pad). Trống, đàn gảy, nhạc tre, motif sáo: film_foley."""
    if not spec["music"]:
        return np.zeros((n, 2), np.float32)
    EA.rng = _rng(seed + 17)
    tt = np.arange(n) / SR
    out = np.zeros((n, 2), np.float32)
    sw = np.clip(tt / max(0.1, swell_in), 0, 1)
    pad = EA.pentatonic_pad(n, swell=sw)
    pad = norm_to(pad, spec["music_level"], gate=-200)
    out[:, 0] += pad.astype(np.float32); out[:, 1] += np.roll(pad, 240).astype(np.float32)
    return out


# ======================================================================= trận: theo nhật ký sự kiện
def load_event_log(path, seg_dur, plan_start_s=0.0):
    """đọc nhật ký trận (dạng engine.render: frames [[t, mv, me, cav, el, bo, fl, alive, camx, zoom]], events [[t, kind, ...]]).
    Mốc thời gian quy về giây tính từ đầu đoạn: dùng khóa start_s/start_ms/time_base_ms nếu có; nếu mốc vượt độ dài đoạn
    thì coi là mốc theo trận và trừ plan_start_s."""
    with open(path, encoding="utf-8") as f:
        log = json.load(f)
    off = 0.0
    for k, scale in (("start_s", 1.0), ("t0", 1.0), ("start_ms", 0.001), ("time_base_ms", 0.001)):
        if isinstance(log.get(k), (int, float)):
            off = float(log[k]) * scale
            break
    fr = log.get("frames") or []
    if not off and fr and fr[-1][0] > seg_dur + 1.0 and plan_start_s > 0:
        off = plan_start_s
    if off:
        log["frames"] = [[f[0] - off] + list(f[1:]) for f in fr]
        log["events"] = [[e[0] - off] + list(e[1:]) for e in log.get("events", [])]
    return log


def battle_layers(log, n, seed):
    """SFX + nền + trống theo nhật ký trận (chép theo engine/audio.cmd_mix). Trả về (sfx, bed, drums) stereo."""
    EA.rng = _rng(seed)
    rng = EA.rng
    dur = n / SR
    v3 = bool(log.get("camera_v3"))
    fr = [f for f in (log.get("frames") or []) if len(f) >= 10]
    sfx, bed, music = EA.Bus(n), EA.Bus(n), EA.Bus(n)
    if fr:
        tf = [f[0] for f in fr]
        camx = lambda t: np.interp(t, tf, [f[8] for f in fr])
        zoom = lambda t: np.interp(t, tf, [f[9] for f in fr])
    else:
        camx = lambda t: 0.0
        zoom = lambda t: 1.0
    pan_of = lambda t, x: float(np.clip((x - camx(t)) * zoom(t) / 60.0, -0.9, 0.9))
    bank = {k: [f() for _ in range(6)] for k, f in (("clash", EA.s_clash), ("arrow", EA.s_whoosh),
                                                       ("shot", EA.s_shot), ("splash", EA.s_splash))}
    last = {}
    for ev in log.get("events", []):
        t, k = ev[0], ev[1]
        if t < 0 or t >= dur:
            continue
        if k == "order":
            typ, kind, team = ev[2], ev[3], ev[4]
            if typ == "charge" and str(kind).startswith("elephant"):
                for d in (0.0, 1.4):
                    sfx.add(EA.s_elephant(), t + d + rng.uniform(0, 0.3), 0.9, rng.uniform(-0.5, 0.5))
            if typ in ("charge", "move") and team == "A" and kind not in ("flag",) and t - last.get("horn", -99) > 8:
                sfx.add(EA.s_horn(), t, 0.6, -0.2); last["horn"] = t
            continue
        if len(ev) < 4:
            continue
        x, z = ev[2], ev[3]
        near = float(np.clip(1.2 - z / 60.0, 0.3, 1.0))
        gap = {"arrow": 0.03, "shot": 0.05, "splash": 0.15, "cannon": 0.2, "impact": 0.1}.get(k, 0.05)
        if t - last.get(k, -99) < gap:
            continue
        last[k] = t
        p = pan_of(t, x)
        if k == "arrow":
            sfx.add(bank["arrow"][int(rng.integers(6))], t, 0.35 * near, p)
        elif k == "shot":
            sfx.add(bank["shot"][int(rng.integers(6))], t, 0.55 * near, p)
        elif k == "cannon":
            sfx.add(EA.s_cannon(), t, 0.9, p)
        elif k == "splash":
            sfx.add(bank["splash"][int(rng.integers(6))], t, (0.3 if v3 else 0.5) * near, p)
        elif k == "impact":
            sfx.add(EA.s_thud(), t, 0.6 * near, p)
    if not fr:
        return sfx.x, bed.x, music.x
    melee = EA.bed_from(fr, 2, n, 0.3)
    t = 0.0
    while t < dur:
        m = float(melee[min(n - 1, int(t * SR))])
        rate = min(14.0, m / 12.0)
        if rate > 0.2:
            sfx.add(bank["clash"][int(rng.integers(6))], t, 0.30 * min(1.0, 0.4 + m / 300), rng.uniform(-0.8, 0.8))
            if rng.random() < 0.5:
                sfx.add(EA.s_thud(), t + 0.03, 0.25, rng.uniform(-0.8, 0.8))
            t += rng.exponential(1.0 / rate)
        else:
            t += 0.1
    cav = EA.bed_from(fr, 3, n, 0.5)
    t = 0.0
    while t < dur:
        c = float(cav[min(n - 1, int(t * SR))])
        if c > 0.5:
            sfx.add(EA.s_gallop(), t, 0.35 * min(1.0, c / 15), rng.uniform(-0.6, 0.6))
        t += 0.38 + rng.uniform(-0.05, 0.05)
    march = EA.bed_from(fr, 1, n, 0.6)
    melee_bed = EA.bed_from(fr, 2, n, 0.8)
    fire = EA.bed_from(fr, 6, n, 1.0)
    tt = np.arange(n) / SR
    roar = EA.bp(EA.noise(n), 220, 1600) * (np.clip(melee_bed / 250, 0, 1.0) * 0.5) * (1 + 0.3 * np.sin(2 * np.pi * 0.37 * tt))
    steps = EA.lp(EA.noise(n), 160) * np.clip(march / 200, 0, 1) * 1.8 * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 1.9 * tt)))
    crackle = np.zeros(n)
    idx = rng.integers(0, n, max(1, int(dur * 220)))
    crackle[idx] = rng.uniform(-1, 1, len(idx))
    crackle = (EA.lp(EA.hp(crackle, 1500), 7000) * 1.5 + EA.lp(EA.noise(n), 500) * 0.6) * np.clip(fire / 40, 0, 1.0)
    if v3:
        crackle *= .3
    amb = roar + steps + crackle
    bed.x[:, 0] += amb.astype(np.float32); bed.x[:, 1] += np.roll(amb, 311).astype(np.float32)
    starts = [e[0] for e in log.get("events", []) if e[1] == "order" and len(e) > 2 and e[2] in ("move", "charge", "advance")]
    t0 = max(0.0, min(starts)) if starts else dur * 0.2
    inten = np.clip(EA.bed_from(fr, 2, n, 2.0) / 200 + EA.bed_from(fr, 1, n, 2.0) / 400, 0.15, 1.0)
    water = str(log.get("preset", "")).startswith(WATER)
    if v3 and water:
        inten = np.maximum(inten, np.clip(.22 + EA.bed_from(fr, 5, n, .6) / 55 + fire / 250, .22, .92))
    beat = 60 / 96
    pattern = [1.0, 0.0, 0.6, 0.0, 1.0, 0.4, 0.6, 0.4]
    t, i = t0, 0
    while t < dur - 1.0:
        a = pattern[i % 8] * float(inten[min(n - 1, int(t * SR))])
        if a > 0:
            music.add(EA.s_drum(1.0 + 0.4 * (i % 8 == 0)), t, 0.55 * a, -0.15 if i % 2 else 0.15)
        t += beat / 2; i += 1
    return sfx.x, bed.x, music.x


# ======================================================================= giọng
def load_voice(path, target_db=-20.0, reverb=0.0):
    """đọc WAV giọng, đưa về SR, chuẩn RMS (phần có tiếng) về target_db; reverb thêm đuôi 0,6 s.
    Trả về (tín hiệu float32, số mẫu lời gốc trước đuôi vang)."""
    y, sr = sf.read(path, dtype="float64", always_2d=False)
    if y.ndim > 1:
        y = y.mean(1)
    if sr != SR:
        y = resample_poly(y, SR, sr)
    y = norm_to(y, target_db, gate=-50)
    core = len(y)
    if reverb > 0:
        out = np.concatenate([y, np.zeros(int(0.6 * SR))])
        for d, a in ((0.043, 0.5), (0.089, 0.35), (0.147, 0.25), (0.231, 0.15), (0.337, 0.08)):
            k = int(d * SR); out[k:k + len(y)] += a * reverb * EA.lp(y, 3500)
        y = out
    return y.astype(np.float32), core


def speech_gate(x, n):
    """đường bao 0..1 cho biết lúc nào có lời (để hạ nền)."""
    v = np.abs(x[:, 0]) + np.abs(x[:, 1])
    ve = EA.movavg(v, int(0.05 * SR))
    gate = (ve > 0.01).astype(float)
    return np.clip(EA.movavg(gate, int(0.45 * SR)) * 1.6, 0, 1)


# ======================================================================= trộn một đoạn
def mix_segment(seg, timed_cues, cue_wavs, spec, out_wav, out_voice, event_log=None, seed=1, first=False, last=False):
    """trộn một đoạn: giọng MC + vai + tiếng hô, SFX trận (nếu có nhật ký), nền, nhạc; hạ nền khi có lời.
    Ghi out_wav (stereo float, dài đoạn + XF giây đuôi) và out_voice (mono 16 kHz, chỉ giọng, dài đúng đoạn).
    Nền vào mềm XF giây ở đầu đoạn (hòa với đuôi đoạn trước); đuôi XF giây sau mốc cuối là phần nền tắt dần
    sẽ cộng chồng lên đầu đoạn sau. Đoạn cuối phim: nền tắt dần 1,5 s trước mốc cuối, không đuôi.
    timed_cues: [{"vid", "role", "seg_start_s", "pan"?}]; cue_wavs: {vid: path}."""
    dur = seg["dur_ms"] / 1000.0
    n = int(round(dur * SR))
    nt = n + int(XF * SR)
    voice, shout, dialog = EA.Bus(nt), EA.Bus(nt), EA.Bus(nt)
    placed = []
    for c in timed_cues:
        p = cue_wavs.get(c["vid"])
        if not p or not os.path.exists(p):
            raise FileNotFoundError(f"thiếu WAV giọng cho cue {c['vid']}: {p}")
        role = c.get("role", "narrator")
        if role == "narrator":
            y, core = load_voice(p, -20.0); bus = voice; pan = 0.0
        elif role == "crowd":
            y, core = load_voice(p, -21.0, reverb=0.35); bus = shout; pan = float(c.get("pan", 0.0))
        else:
            y, core = load_voice(p, -20.5, reverb=0.06); bus = dialog; pan = float(c.get("pan", 0.0))
        t = float(c["seg_start_s"])
        if t < 0 or t * SR + core > n + 1:   # lịch cue đã kiểm (không cắt lời); đây là chốt an toàn
            raise ValueError(f"cue {c['vid']} ngoài đoạn {seg['seg_id']}: {t:.2f}–{t + core / SR:.2f}s, đoạn {dur:.2f}s")
        bus.add(y, t, 1.0, pan)
        placed.append(c["vid"])
    sfx = bed = drums = np.zeros((nt, 2), np.float32)
    if event_log:
        sfx, bed, drums = battle_layers(event_log, nt, seed)
    amb = ambience_layers(spec, nt, seed + 1)
    mus = music_layers(spec, nt, seed + 2)
    speech = voice.x + dialog.x + shout.x
    gate = speech_gate(speech, nt)
    # foley/nền/nhạc phụ theo bảng từ khóa: tiếng động ưu tiên rơi vào khoảng lặng lời (gate)
    fol = FF.render_foley(spec.get("foley") or {}, nt, seed + 3, gate, battle=bool(event_log or spec.get("battle")),
                          music=bool(spec.get("music", True) or spec.get("music_gaps_only")),
                          music_gaps_only=bool(spec.get("music_gaps_only")),
                          music_level=float(spec.get("music_level", -30.5)), water=bool(spec.get("water")))
    duck = db(-14.0 * gate)
    duck_amb = db(-10.0 * gate)
    dial = spec.get("music_duck_dialog") or spec.get("bed_duck_dialog")
    dgate = speech_gate(dialog.x + shout.x, nt) if dial else 0.0
    mduck = duck * db(-16.0 * dgate) if spec.get("music_duck_dialog") else duck
    if spec.get("bed_duck_dialog"):                  # "tắt nền khi nhân vật nói"
        duck_amb = duck_amb * db(-10.0 * dgate)
    duck_sh = db(-4.0 * speech_gate(voice.x + dialog.x, nt))
    beds = (sfx * 0.8 + fol["sfx"]) * duck[:, None] + bed * 0.35 * duck[:, None] + \
        (amb + fol["amb"]) * duck_amb[:, None] + \
        ((mus + fol["mus"] + fol["drums"] * 0.6) * mduck[:, None] + drums * 0.6 * duck[:, None])
    # nền vào/ra mềm ở hai đầu đoạn (giọng không bị ảnh hưởng); đuôi XF dùng để hòa sang đoạn sau
    env = np.ones(nt, np.float32)
    k = int(XF * SR)
    if k:
        env[:k] = np.sin(np.linspace(0, np.pi / 2, k)) ** 2
        if last:
            kl = min(n, int(1.5 * SR))
            env[n - kl:n] = np.cos(np.linspace(0, np.pi / 2, kl)) ** 2
            env[n:] = 0.0
        else:
            env[n:n + k] = np.cos(np.linspace(0, np.pi / 2, k)) ** 2
    mix = (voice.x + dialog.x) * 1.25 + shout.x * duck_sh[:, None] * 0.9 + beds * env[:, None]
    sos = butter(4, 15000, "low", fs=SR, output="sos")
    mix = np.stack([sosfiltfilt(sos, mix[:, c]) for c in (0, 1)], 1).astype(np.float32)
    os.makedirs(os.path.dirname(os.path.abspath(out_wav)), exist_ok=True)
    sf.write(out_wav, mix, SR, subtype="FLOAT")
    vq = (speech[:n, 0] + speech[:n, 1]) * 0.5
    sf.write(out_voice, resample_poly(vq, QA_SR, SR).astype(np.float32), QA_SR, subtype="FLOAT")
    return {"samples": n, "tail": nt - n, "cues": placed, "peak": float(np.abs(mix).max()),
            "speech_rms_db": rms_db(speech[:n, 0]), "beds_rms_db": rms_db(beds[:n, 0], gate=-90),
            "foley_rms_db": rms_db((fol["sfx"] + fol["amb"])[:n, 0], gate=-90),
            "beds_under_speech_db": _masked_rms(beds[:n, 0] * env[:n], gate[:n] > 0.5),
            "beds_gap_db": _masked_rms(beds[:n, 0] * env[:n], gate[:n] < 0.1),
            "speech_mix_db": rms_db(((voice.x + dialog.x) * 1.25 + shout.x * 0.9)[:n, 0]),
            "sounds": list(spec.get("sounds", []))}


def _masked_rms(x, mask):
    """RMS (dBFS) của phần tín hiệu tại các mẫu mask=True (đo nền dưới lời / trong khoảng lặng)."""
    x = np.asarray(x, np.float64)[np.asarray(mask, bool)]
    return float(20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)) if x.size > SR // 10 else None


# ======================================================================= ghép cả phim
def assemble(seg_wavs, seg_voice, out_wav, out_voice, fade_tail=0.05):
    """nối các WAV đoạn theo thứ tự: phần đuôi XF của đoạn trước cộng chồng vào đầu đoạn sau (hòa nền).
    Ghi tuần tự, không nạp cả phim vào RAM. Trả về tổng số mẫu."""
    carry = None
    total = 0
    with sf.SoundFile(out_wav, "w", SR, 2, subtype="FLOAT") as fo:
        for i, (p, body) in enumerate(seg_wavs):
            y, sr = sf.read(p, dtype="float32", always_2d=True)
            assert sr == SR
            yb, yt = y[:body], y[body:]
            if carry is not None:
                m = min(len(carry), len(yb))
                yb[:m] += carry[:m]
            last = i == len(seg_wavs) - 1
            if last and fade_tail:
                k = min(len(yb), int(fade_tail * SR))
                yb[-k:] *= np.linspace(1, 0, k, dtype=np.float32)[:, None]
            fo.write(yb)
            total += len(yb)
            carry = yt if len(yt) else None
    with sf.SoundFile(out_voice, "w", QA_SR, 1, subtype="FLOAT") as fv:
        for p in seg_voice:
            v, _ = sf.read(p, dtype="float32")
            fv.write(v)
    return total


# ======================================================================= master + đo
def ff(args, **kw):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostdin"] + args, capture_output=True, text=True, **kw)


def loudnorm_measure(path, extra_af=""):
    r = ff(["-i", path, "-vn", "-af", extra_af + "loudnorm=I=-14:TP=-1.5:print_format=json", "-f", "null", "-"])
    s = r.stderr
    if "{" not in s:
        raise RuntimeError(f"không đo được loudness {path}: {s[-800:]}")
    return json.loads(s[s.rindex("{"):s.rindex("}") + 1])


def ebur128(path):
    """đo bằng bộ ebur128 (true peak): {'I': LUFS, 'LRA': LU, 'TP': dBTP}."""
    r = ff(["-nostats", "-i", path, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"])
    s = r.stderr
    i = s.rfind("Summary:")
    tail = s[i:] if i >= 0 else s
    g = lambda pat: (lambda m: float(m.group(1)) if m else None)(re.search(pat, tail))
    return {"I": g(r"I:\s+(-?[\d.]+|-inf)\s+LUFS"), "LRA": g(r"LRA:\s+(-?[\d.]+)\s+LU"),
            "TP": g(r"Peak:\s+(-?[\d.]+|-inf)\s+dBFS")}


def master(premix, workdir, target_i=-14.0, tp_max=-1.5, log=print):
    """loudnorm hai lượt (như engine/audio.cmd_mix) rồi mã hóa AAC 256k; chỉnh gain tới khi đỉnh thật trên AAC
    ≤ tp_max. Trả về (đường dẫn .m4a, thông số đo trên AAC)."""
    js = loudnorm_measure(premix, PRE_CHAIN)
    af = PRE_CHAIN + (f"loudnorm=I={target_i}:TP=-2:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
                      f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true"
                      ",alimiter=limit=0.7:attack=1:release=40:level=false")
    mwav = os.path.join(workdir, "master.wav")
    r = ff(["-y", "-loglevel", "error", "-i", premix, "-af", af, "-ar", str(SR), "-c:a", "pcm_f32le", mwav])
    if r.returncode:
        raise RuntimeError(r.stderr[-1500:])
    m4a = os.path.join(workdir, "audio.m4a")
    tries = []

    def enc(gain):
        r = ff(["-y", "-loglevel", "error", "-i", mwav, "-af", f"volume={gain:.3f}dB", "-c:a", "aac", "-b:a", "256k",
                "-ar", str(SR), "-ac", "2", "-metadata", f"comment={AI_LABEL}", m4a])
        if r.returncode:
            raise RuntimeError(r.stderr[-1500:])
        j = loudnorm_measure(m4a)
        res = {"gain_db": round(gain, 3), "I": float(j["input_i"]), "TP": float(j["input_tp"]), "LRA": float(j["input_lra"])}
        tries.append(res)
        log(f"  vòng chỉnh đỉnh: gain {gain:+.2f} dB -> {res['I']} LUFS, {res['TP']} dBTP")
        return res
    gain, lo, hi = 0.0, None, 0.6
    res = enc(gain)
    for _ in range(7):
        ok_tp = res["TP"] <= tp_max
        if ok_tp:
            lo = gain
            if res["TP"] > tp_max - 0.7 or abs(res["I"] - target_i) <= 0.3 or hi - gain < 0.1:
                break
            gain = (gain + hi) / 2
        else:
            hi = gain
            gain = (lo + gain) / 2 if lo is not None else gain - (res["TP"] - tp_max + 0.15)
        res = enc(gain)
    if res["TP"] > tp_max and lo is not None:
        res = enc(lo)
    os.remove(mwav)
    return m4a, {"first_pass": {k: js[k] for k in ("input_i", "input_tp", "input_lra")}, "tries": tries, "final": res}

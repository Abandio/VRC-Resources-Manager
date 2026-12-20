import re, unicodedata

MODELS = "Chiffon Lime Chocolat Mafuyu Kaguya Chiroar Kirisame Manuka Kikyo Selestia Shinano Airi Moe Shinra Sio Maya Mizuki Rurune Cian Karin Grus Anomea Lasyusha Lapwing Leefa Lunalitt Mamehinata Mamefriends Milltina Milfy Eku Flare Lazuli Lumina Mao Ichigo Mayo Kipfel Komado Plum Salt Nagi Ririka Shiratsume Rindo Ramune Miru Misaki Marubody Marycia Lowtus Kumaly RearAlice Yugi Miyo Imeris Minase Soraha Anon Velle Nozomi Kalne Dami Uzuki Lzebul Marshmero Bokusei Komano Kuuta Milk Rumi AliceWiz Perula Mishe Meiyun Powan Rusk DeltaFlair".split()
aliases = {
    "시폰": "Chiffon",
    "라임": "Lime",
    "쇼콜라": "Chocolat",
    "마후유": "Mafuyu",
    "마누카": "Manuka",
    "키쿄": "Kikyo",
    "모에": "Moe",
    "마야": "Maya",
    "시나노": "Shinano",
    "셀레스티아": "Selestia",
    "신라": "Shinra",
    "카린": "Karin",
    "미즈키": "Mizuki",
    "린도": "Rindo",
    "모에용": "Moe",
    "シフォン": "Chiffon",
    "戚风": "Chiffon",
    "ライム": "Lime",
    "青柠": "Lime",
    "ショコラ": "Chocolat",
    "巧克力酱": "Chocolat",
    "真冬": "Mafuyu",
    "まふゆ": "Mafuyu",
    "マヌカ": "Manuka",
    "輝夜": "Kaguya",
    "辉夜": "Kaguya",
    "桔梗": "Kikyo",
    "森羅": "Shinra",
    "森罗": "Shinra",
    "シナノ": "Shinano",
    "しなの": "Shinano",
    "セレスティア": "Selestia",
    "萌用": "Moe",
    "萌対応": "Moe",
    "カリン": "Karin",
    "舞夜": "Maya",
    "竜胆": "Rindo",
    "ミルティナ": "Milltina",
    "ミルフィ": "Milfy",
    "愛莉": "Airi",
    "水瀬": "Minase",
    "瑞希": "Mizuki",
    "ルルネ": "Rurune",
    "まめひなた": "Mamehinata",
    "ラシューシャ": "Lasyusha",
}
variants = {
    "miltina": "Milltina",
    "manukaa": "Manuka",
    "mayfuyu": "Mafuyu",
    "mfuyu": "Mafuyu",
    "lamune": "Ramune",
    "chifon": "Chiffon",
    "kikyou": "Kikyo",
    "celestia": "Selestia",
    "mafu": "Mafuyu",
    "seltia": "Selestia",
}
norm = {m.lower(): m for m in MODELS} | variants


def recognize(s):
    s = unicodedata.normalize("NFKC", s)
    s = re.sub(
        r"(?i)Flare[- _](?:sneakers|jersey|hair)|LimeStreet|FlareJersey|ライムストリート|(?:\S+)?\.blend1?\b",
        " ",
        s,
    )
    s = re.sub(r"(?i)(mafuyu)(?:and)?cian", r"\1 Cian", s)
    s = re.sub("(?i)limechiffon|chiffonlime", "Lime Chiffon", s)
    return {norm[m] for m in re.findall(r"[a-z]+", s.lower()) if m in norm} | {
        v for k, v in aliases.items() if k in s
    }


def order(ms):
    return sorted(ms, key=lambda m: MODELS.index(m) if m in MODELS else 999)

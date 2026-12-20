"""Stage one verified preview without expanding a package onto the filesystem."""

import sys, argparse, hashlib, re, zipfile
from io import BytesIO
from pathlib import Path
from PIL import Image
from intake import check, lib, safe, members

LIMIT = 39_000_000


def fetch(url):
    import requests

    with requests.get(url, timeout=(8, 24), stream=True, allow_redirects=False) as r:
        check(r.status_code == 200, f"BOOTH HTTP {r.status_code}")
        data = bytearray()
        for part in r.iter_content(65536):
            data.extend(part)
            check(len(data) < LIMIT, "图片超限")
        return bytes(data)


def booth(code):
    import json

    check(re.fullmatch(r"[1-9]\d{0,9}", code), "请填写确认的 BOOTH 商品号")
    url = "https://booth.pm/ja/items/" + code
    info = json.loads(fetch(url + ".json"))
    check(
        str(info["id"]) == code
        and not info["is_adult"]
        and not info["is_placeholder"]
        and info["images"],
        "无可用公开主图",
    )
    image = info["images"][0]["original"]
    check(
        image.startswith("https://booth.pximg.net/") and "/i/" + code + "/" in image,
        "主图地址不匹配",
    )
    return fetch(image), dict(source="BOOTH", ref=url, title=info["name"], booth=code)


def from_zip(p, name):
    with zipfile.ZipFile(safe(p)) as z:
        entry = z.getinfo(name)
        check(0 < entry.file_size < LIMIT, "图片大小超限")
        return z.read(entry), dict(source="压缩包", ref=str(p) + "!" + name)


def inspect(data):
    check(len(data) < LIMIT, "图片过大")
    with Image.open(BytesIO(data)) as im:
        check(
            im.width * im.height <= 45_000_000 and im.format in ("JPEG", "PNG", "WEBP"),
            "不支持的图片",
        )
        ext = {"JPEG": "jpg", "PNG": "png", "WEBP": "webp"}[im.format]
        im.verify()
    with Image.open(BytesIO(data)) as im:
        im.load()
    return ext


def stage():
    return lib.APP / "work" / "import-previews"


def save(data, ref):
    ext = inspect(data)
    stage().mkdir(exist_ok=True, parents=True)
    safe(stage())
    token = hashlib.sha256(data).hexdigest()
    p = stage() / (token + "." + ext)
    if not p.exists():
        with p.open("xb") as f:
            f.write(data)
    check(safe(p).read_bytes() == data, "暂存图片已更改")
    record = {**ref, "sha256": token, "file": p.name}
    name = hashlib.sha256(str(record).encode()).hexdigest()
    lib.write(stage() / (name + ".json"), record)
    return name


def load(token):
    check(re.fullmatch("[a-f0-9]{64}", token), "cover 应为 preview.py 生成的令牌")
    meta = lib.read(safe(stage() / (token + ".json")))
    check(hashlib.sha256(str(meta).encode()).hexdigest() == token, "预览记录已改变")
    check(
        re.fullmatch(r"[a-f0-9]{64}\.(?:jpg|png|webp)", meta["file"]), "图片路径不正确"
    )
    p = safe(stage() / meta["file"])
    check(p.stat().st_size < LIMIT, "图片过大")
    data = p.read_bytes()
    check(
        hashlib.sha256(data).hexdigest() == meta["sha256"]
        and p.suffix == "." + inspect(data),
        "暂存图片不一致",
    )
    return p, meta


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("booth").add_argument("id")
    sub.add_parser("list").add_argument("archive", type=Path)
    z = sub.add_parser("zip")
    z.add_argument("archive", type=Path)
    z.add_argument("entry")
    local = sub.add_parser("image")
    local.add_argument("file", type=Path)
    local.add_argument(
        "source", choices=["Original", "Archive", "原图", "压缩包", "Blender", "Prefab"]
    )
    local.add_argument("ref")
    a = ap.parse_args()
    if a.cmd == "list":
        for path in members(safe(a.archive)):
            if re.search(r"\.(?:jpe?g|png|webp|blend|prefab)$", path, re.I):
                print(path)
        sys.exit(0)
    if a.cmd == "booth":
        data, meta = booth(a.id)
    elif a.cmd == "zip":
        data, meta = from_zip(a.archive, a.entry)
    else:
        p = safe(a.file)
        check(p.stat().st_size < LIMIT, "图片过大")
        data, meta = p.read_bytes(), dict(source=a.source, ref=a.ref)
    token = save(data, meta)
    print("cover =", token)
    print(load(token))

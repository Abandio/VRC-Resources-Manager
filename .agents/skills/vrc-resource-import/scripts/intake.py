"""Read-only intake discovery. Candidate labels are suggestions for the agent."""

from pathlib import Path
import hashlib, json, re, subprocess, sys, unicodedata, zipfile, os, shutil
from collections import defaultdict

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
import library as lib
from models import norm, aliases, recognize, order

NUMBERED = re.compile(r"([1-9]\d{0,8})[ _.-]+(.+)")
PACK = re.compile(
    r"(?i)(?:\.(?:zip|7z|rar)(?:\.\d{3})?|\.(?:z|r)\d\d|\.\d{3}|\.unitypackage)$"
)
PART = re.compile(r"(?i)(?:\.part\d+\.rar|\.(?:z|r)\d\d|\.\d{3})$")
INCOMPLETE = re.compile(r"(?i)\.(?:tmp|crdownload|part|aria2|download|!qb)$")
GENERIC = re.compile(
    r"(?i)^(?:materials?|textures?|psd|fbx|unity|prefab|avatar|base|data|full|readme|cover|preview|files?|新建文件夹|本体|贴图|说明|封面|素材|衣服|服装|合集|衣装|衣装データ)$"
)
CODE = re.compile(r"(?i)^(?:[a-z]{0,5}[-_ ]?\d{3,}|[a-f0-9]{12,})$")
BOOTH = re.compile(r"(?<!\d)([1-9]\d{5,6})(?!\d)")
IGNORE = {
    "desktop.ini",
    "thumbs.db",
    "__macosx",
    ".ds_store",
    "$recycle.bin",
    "system volume information",
    ".git",
    "__pycache__",
}
TYPES = (
    set(lib.FORMATS)
    | set(lib.PICS)
    | {
        "blend1",
        "blend2",
        "blend3",
        "obj",
        "glb",
        "gltf",
        "pmx",
        "vmd",
        "anim",
        "ogg",
        "flac",
        "spp",
        "kra",
        "unitypackage",
        "mat",
        "psb",
        "vsix",
        "vcc",
        "dll",
        "shader",
    }
)
CATS = [
    ("鞋袜", r"靴|신발|鞋|袜|シューズ|ヒール|sneaker|loafer|shoes?|boots?|socks?"),
    ("发型", r"hair|헤어|髪|ヘア|发型|头发"),
    ("妆容与贴图", r"メイク|化粧|妆|瞳|makeup|eye.?tex|skin|贴图|纹理|ネイル"),
    (
        "动作与表情",
        r"gesture|animat|emote|pose|dance|locomotion|表情|动作|ダンス|ポーズ",
    ),
    (
        "服装",
        r"outfit|dress|cloth|jacket|skirt|hoodie|衣装|의상|衣服|服装|ワンピ|制服|裙|コーデ|シャツ|sweater",
    ),
    (
        "配饰",
        r"配饰|액세서리|饰品|メガネ|ピアス|アクセサリ|glasses|earring|ribbon|necklace|bracelet|帽子|リボン",
    ),
    ("插件与工具", r"plugin|tool|editor|插件|工具|ツール|optimizer"),
    ("身体与预制件", r"body|素体|身体"),
    ("模型本体", r"模型本体|オリジナル3dモデル|avatar.?base|本体|\.vrm\b"),
    ("道具", r"prop|gimmick|ギミック|道具|武器|sword"),
    ("音频", r"\.(mp3|wav|ogg|flac)\b"),
]
SEVEN = Path(
    shutil.which("7z")
    or Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "7-Zip" / "7z.exe"
)


def check(ok, msg):
    if not ok:
        raise ValueError(str(msg))


def inbox():
    return lib.APP / lib.INBOX_NAME


def safe(p):
    p = Path(p).absolute()
    check(p.resolve(strict=True) == p and lib.plain(p), f"禁止联接或重定向路径 {p}")
    return p


def digest(obj):
    return hashlib.sha256(
        json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()
    ).hexdigest()


def snapshot(c):
    return digest(
        [
            c.base,
            c.imported,
            c.meta,
            {
                i: [
                    r["folder"],
                    r["name"],
                    r["cat"],
                    r["models"],
                    r["cover"],
                    r["files"],
                ]
                for i, r in c.rows.items()
            },
        ]
    )


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def signature(p):
    s = p.stat()
    return [s.st_size, str(s.st_mtime_ns), str(s.st_ino)]


def where(p):
    if p.is_relative_to(inbox()):
        return "move"
    if not p.is_relative_to(lib.ROOT):
        check(not p.is_relative_to(lib.APP), f"管理器内部文件不能作为资源 {p}")
        return "copy"
    parts = p.relative_to(lib.ROOT).parts
    if (
        len(parts) >= 2
        and parts[0] in lib.ZONES
        and NUMBERED.fullmatch(parts[1])
        and (lib.ROOT / parts[0] / parts[1]).is_dir()
    ):
        raise ValueError(f"已编号目录请走管理器刷新 {p}")
    return "move"


def ignored(p):
    return (
        not lib.plain(p) or p.name.lower() in IGNORE or p.name.startswith((".", "~$"))
    )


def direct(source, unit):
    """Partition, directory of resources, or one explicit resource."""
    safe(source)
    if source.is_dir() and (
        (source / "ProjectSettings").is_dir() and (source / "Assets").is_dir()
    ):
        unit = True
    if source.is_file() or unit:
        check(
            source not in (lib.ROOT, inbox(), *(lib.ROOT / z for z in lib.ZONES)),
            "不能把库或分区作为单个资源",
        )
        where(source)
        yield source
        return
    if source not in (lib.ROOT, inbox(), *(lib.ROOT / z for z in lib.ZONES)):
        where(source)
        check(
            not any(r.is_relative_to(source) for r in (lib.ROOT, lib.APP)),
            "请指定更小的来源目录",
        )
    for f in sorted(source.iterdir(), key=lambda p: p.name.casefold()):
        if ignored(f):
            continue
        if source in (inbox(), lib.ROOT) and f.name in lib.ZONES and f.is_dir():
            yield from direct(f, False)
        elif (
            source.parent == lib.ROOT
            and source.name in lib.ZONES
            and f.is_dir()
            and NUMBERED.fullmatch(f.name)
        ):
            continue
        else:
            yield f


def tree(p):
    if p.is_file():
        yield p
        return
    unity = (p / "Assets").is_dir() and (p / "ProjectSettings").is_dir()
    for child in sorted(p.iterdir(), key=lambda f: f.name.casefold()):
        if child.name.lower() in IGNORE:
            continue
        if unity and child.name.lower() in {
            "library",
            "temp",
            "logs",
            "obj",
            "usersettings",
        }:
            continue
        check(lib.plain(child), f"包含联接，需单独处理 {child}")
        yield from tree(child)


def inventory(sources, unit):
    roots = (
        list(map(lambda s: Path(s).absolute(), sources))
        if sources
        else [inbox(), lib.ROOT]
    )
    check(not unit or sources, "--unit 需要指定来源")
    data, skipped = {}, []
    for root in roots:
        for top in direct(root, unit):
            try:
                mode = where(top)
                files = list(tree(top))
                if not files:
                    continue
                check(not any(INCOMPLETE.search(f.name) for f in files), "下载未完成")
                check(
                    any(PACK.search(f.name) or lib.ext(f.name) in TYPES for f in files),
                    "未识别到资源文件",
                )
                if (top / "ProjectSettings").is_dir() or any(
                    f.suffix.lower()
                    in (
                        ".blend",
                        ".blend1",
                        ".blend2",
                        ".blend3",
                        ".unity",
                        ".prefab",
                        ".meta",
                        ".gltf",
                        ".obj",
                    )
                    for f in files
                ):
                    mode = "copy"
                entries = []
                for f in files:
                    rel = (
                        f.relative_to(top.parent).as_posix()
                        if top.is_file()
                        else f.relative_to(top).as_posix()
                    )
                    entries.append(
                        dict(
                            path=str(f),
                            rel=rel,
                            stat=signature(f),
                            mode=mode,
                            top=str(top),
                        )
                    )
            except (ValueError, OSError) as ex:
                skipped.append([str(top), str(ex)])
                continue
            for item in entries:
                check(item["path"] not in data, "扫描范围重复")
                data[item["path"]] = item
    return data, skipped


def members(p):
    if p.suffix.lower() == ".zip":
        with zipfile.ZipFile(p) as z:
            return [i.filename for i in z.infolist()[:6000] if not i.is_dir()]
    if p.suffix.lower() in (".7z", ".rar", ".001") and SEVEN.exists():
        r = subprocess.run(
            [str(SEVEN), "l", "-ba", "-slt", "-sccUTF-8", "-p-", "--", str(p)],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            timeout=20,
            encoding="utf8",
            errors="replace",
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        check(r.returncode == 0, "无法列目录")
        return re.findall(r"(?m)^Path = (.+)$", r.stdout)[:6000]
    if p.suffix.lower() == ".unitypackage":
        import tarfile

        paths = []
        with tarfile.open(p, "r|gz") as t:
            for entry in t:
                if t.offset > 96 * 1024**2 or len(paths) >= 250:
                    break
                if (
                    entry.isfile()
                    and entry.name.endswith("/pathname")
                    and entry.size <= 4096
                ):
                    paths.append(
                        t.extractfile(entry)
                        .read()
                        .decode("utf8", "replace")
                        .strip("\0\n")
                    )
        return paths
    return []


def clean(t):
    t = unicodedata.normalize("NFKC", t)
    t = re.sub(r"(?i)(?:\.part\d+)?\.(?:zip|rar|7z)(?:\.\d{3})?$", "", t)
    t = re.sub(r"(?i)[ _-]*[（(]\d+[）)]$", "", t)
    t = re.sub(
        r"(?i)(?:^|[ _-])(?:v(?:er(?:sion)?)?\.?\s*\d+(?:[._]\d+)*[a-z]?|20\d{6}|[1-9]\d{5,6}|materials?|textures?|psd|fbx|unitypackage|贴图|材质)(?=[ _-]|$)",
        " ",
        t,
    )
    pieces = re.split(r"[\s_【】\[\]()]+", t)
    stripped = [
        v
        for v in pieces
        if v.lower() not in norm
        and v not in aliases
        and v.lower() not in ("for", "対応", "用")
    ]
    s = " ".join(stripped).strip(" .-_")
    return s or " ".join(pieces).strip(" .-_") or t


def key(t):
    return re.sub(r"[\W_]+", "", unicodedata.normalize("NFKC", t).casefold())


def title(p):
    if p.is_dir():
        return clean(p.name)
    return clean(
        re.sub(r"(?i)\.(?:z|r)\d\d$", "", p.name)
        if PACK.search(p.name) and p.suffix.lower() != ".unitypackage"
        else p.stem
    )


def booth_map(c):
    found = defaultdict(set)
    data = lib.DATA / "covers.json"
    if data.exists():
        for i, r in lib.read(data).items():
            m = re.fullmatch(
                r"https://booth\.pm/(?:\w+/)?items/(\d+)", r.get("ref", "")
            )
            if m and i in c.rows:
                found[m[1]].add(i)
    for i, r in c.imported.items():
        if r.get("booth") and i in c.rows:
            found[r["booth"]].add(i)
    return found


def suggest(top, files):
    txt = [top.name] + [f["rel"] for f in files]
    hints, trouble = [], []
    for f in files:
        p = Path(f["path"])
        if PACK.search(p.name):
            try:
                hints += members(p)
            except Exception as ex:
                trouble.append(p.name + " · " + type(ex).__name__)
    clues = [
        h
        for h in hints
        if re.search(r"(?i)\.(?:unitypackage|fbx|prefab|vrm|blend|unity|psd)$", h)
    ]
    evidence = " ".join(txt + clues)
    name = title(top)
    codes = BOOTH.findall(top.name)
    internal = list(
        dict.fromkeys(
            clean(Path(h).stem)
            for h in clues
            if h.lower().endswith((".unitypackage", ".vrm", ".prefab", ".fbx"))
        )
    )
    if CODE.fullmatch(name) or GENERIC.fullmatch(name):
        name = next(
            (
                s
                for s in internal
                if len(s) > 2 and not CODE.fullmatch(s) and not GENERIC.fullmatch(s)
            ),
            name,
        )
    zone = top.parent.name if top.parent.name in lib.ZONES else "Avatar"
    if zone == "Avatar" and top.parent.name != "Avatar":
        if re.search(
            r"(?i)自制|自作|자작|originals|\.blend\d*\b|projectsettings/", " ".join(txt)
        ):
            zone = lib.SELF_ZONE
        elif re.search(r"(?i)ワールド|월드|世界|场景|\budon|world|\.unity\b", evidence):
            zone = "World"
    cat = next((k for k, p in CATS if re.search(p, evidence, re.I)), "其他")
    if zone == "World":
        cat = "场景互动"
    if zone == lib.SELF_ZONE and re.search(r"(?i)\.blend\d*\b", evidence):
        cat = "Blender 工程"
    elif zone == lib.SELF_ZONE and re.search(
        r"(?i)projectsettings/|\.unity\b", evidence
    ):
        cat = "Unity 工程"
    elif cat == "其他" and all(lib.ext(f["path"]) in lib.PICS for f in files):
        cat = "参考图"
    ms = order(recognize(evidence)) if zone == "Avatar" else []
    if name in ms and cat == "其他":
        cat = "模型本体"
    if not name or CODE.fullmatch(name) or GENERIC.fullmatch(name):
        trouble.append("需核实资源名")
    if cat == "其他":
        trouble.append("需核实分类")
    if top.is_dir() and (
        len(internal) > 1 or sum(bool(PACK.search(f["path"])) for f in files) > 1
    ):
        trouble.append("核对是否多个商品")
    if codes:
        trouble.append("数字仅为候选，需核实商品页")
    return dict(
        name=name,
        zone=zone,
        cat=cat,
        models=ms,
        booth="",
        codes=codes,
        target=None,
        cover="",
        issue="",
        hints=(clues or hints)[:10],
        review=trouble,
        files=[f["path"] for f in files],
    )


def scan(sources=(), unit=False):
    c = lib.Catalog()
    data, skipped = inventory(sources, unit)
    groups, bytop = {}, defaultdict(list)
    product = booth_map(c)
    sources_seen = defaultdict(set)
    for i, entry in c.imported.items():
        if i in c.rows:
            for origin in entry.get("origins", []):
                sources_seen[origin].add(i)
    # Use size as a cheap filter. Only hash relevant archive candidates.
    old = defaultdict(list)
    for i, r in c.rows.items():
        for f in r["files"]:
            if f["size"] and PACK.search(f["path"]) and not PART.search(f["path"]):
                old[f["size"]].append((i, lib.ROOT / r["folder"] / f["path"]))
    bysize = defaultdict(int)
    for f in data.values():
        bysize[f["stat"][0]] += 1
    same = {}
    cached = {}

    def hashed(p):
        if p not in cached:
            cached[p] = sha(safe(p))
        return cached[p]

    for f in data.values():
        bytop[Path(f["top"])].append(f)
    for top, files in bytop.items():
        g = suggest(top, files)
        hits = set()
        for code in g["codes"]:
            hits.update(product.get(code, ()))
        identical = set()
        for f in files:
            path = Path(f["path"])
            size = f["stat"][0]
            if not size or not PACK.search(path.name) or PART.search(path.name):
                continue
            for i, p in old[size]:
                if hashed(path) == hashed(p):
                    identical.add(i)
        if identical:
            g["review"].append("含相同内容的包 #" + "、#".join(sorted(identical)))
            hits.update(identical)
        if not hits and sources_seen.get(digest(str(top).casefold())):
            hits.update(sources_seen[digest(str(top).casefold())])
            g["review"].append("同一来源路径已入库，核实是否为同一商品或工程")
        if not hits:
            hits = {
                i
                for i, r in c.rows.items()
                if r["zone"] == g["zone"]
                and key(r["name"]) == key(g["name"])
                and not GENERIC.fullmatch(g["name"])
            }
        if len(hits) == 1:
            g["target"] = int(next(iter(hits)))
            row = c.item(g["target"])
            g.update(zone=row["zone"], cat=row["cat"], name=row["name"])
        elif hits:
            g["review"].append("多个候选编号 " + ",".join(sorted(hits)))
        k = (
            ("id", g["target"])
            if g["target"]
            else (
                g["zone"],
                key(g["name"]) if not GENERIC.fullmatch(g["name"]) else str(top),
            )
        )
        if (
            len(files) == 1
            and not top.is_dir()
            and PACK.search(top.name)
            and not PART.search(top.name)
            and top.stat().st_size
            and bysize[top.stat().st_size] > 1
        ):
            k = same.setdefault(hashed(top), k)
        if k not in groups:
            groups[k] = g
        else:
            item = groups[k]
            if item["cat"] == "其他":
                item["cat"] = g["cat"]
            for field in ("codes", "hints", "models", "review", "files"):
                item[field] = list(dict.fromkeys(item[field] + g[field]))
            item["review"].append("已按名称或商品号合并，请核对")
    return dict(
        format=1,
        root=str(lib.ROOT),
        sources=[str(Path(p).absolute()) for p in sources],
        unit=unit,
        catalog=snapshot(c),
        inventory=digest(data),
        items=list(groups.values()),
        skipped=skipped,
    )

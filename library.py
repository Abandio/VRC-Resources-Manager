"""Local catalog. All paths used by the browser are looked up by ID and file index."""

import os, re, json, time, shutil, subprocess, sys, threading, mimetypes, logging, webbrowser, secrets, urllib.request
from pathlib import Path
from contextlib import contextmanager, nullcontext
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlsplit
from models import aliases, recognize, order
from PIL import Image, ImageOps
from io import BytesIO

APP = Path(__file__).resolve().parent
CONFIG = APP / "config.json"
settings = json.loads(CONFIG.read_text(encoding="utf-8-sig")) if CONFIG.exists() else {}
ROOT = (APP / settings.get("root", "Library")).absolute()
INBOX_NAME = "待入库" if (APP / "待入库").is_dir() else "Inbox"
SELF_ZONE = "自制" if (ROOT / "自制").is_dir() else "Originals"
if (
    ROOT.resolve() != ROOT
    or ROOT.parent == ROOT
    or APP.is_relative_to(ROOT)
    or (ROOT.is_relative_to(APP) and ROOT != APP / "Library")
):
    raise ValueError(
        "Choose Library or a dedicated external folder for the library root."
    )
DATA = APP / "data"
WEB = APP / "web"
CACHE = APP / "cache"
PORT = int(settings.get("port", 17861))
if not 1024 <= PORT <= 65535:
    raise ValueError("Invalid port")
HOST = f"127.0.0.1:{PORT}"
URL = "http://" + HOST
TOKEN = secrets.token_urlsafe(24)
ZONES = ("Avatar", "World", SELF_ZONE)
KINDS = [
    "模型本体",
    "服装",
    "配饰",
    "发型",
    "妆容与贴图",
    "鞋袜",
    "身体与预制件",
    "动作与表情",
    "道具",
    "插件与工具",
    "场景互动",
    "Blender 工程",
    "Unity 工程",
    "音频",
    "参考图",
    "合集与资料",
    "其他",
]
FORMATS = {
    "zip": "ZIP",
    "7z": "7Z",
    "rar": "RAR",
    "unitypackage": "Unity",
    "blend": "Blender",
    "fbx": "FBX",
    "psd": "PSD",
    "vrm": "VRM",
    "wav": "音频",
    "mp3": "音频",
    "001": "分卷",
    "002": "分卷",
    "003": "分卷",
    "unity": "Unity",
    "prefab": "Unity",
    "clip": "CLIP",
}
PICS = ("png", "jpg", "jpeg", "webp", "gif")
logging.basicConfig(
    filename=APP / "manager.log",
    encoding="utf-8",
    level=logging.INFO,
    format="%(asctime)s %(message)s",
)


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def write(path, obj):
    tmp = path.with_suffix(".tmp")
    with tmp.open("w", encoding="utf8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def plain(p):
    return not p.is_symlink() and not p.is_junction()


def inside(p):
    if not p.exists() or p.resolve() != p or p != ROOT and ROOT not in p.parents:
        raise ValueError("路径不可用，请刷新资源库。")
    return p


def ext(s):
    return s.rsplit(".", 1)[-1].lower()


def discover(folder):
    for base, dirs, files in os.walk(
        folder, onerror=lambda ex: (_ for _ in ()).throw(ex)
    ):
        dirs[:] = [d for d in dirs if plain(Path(base) / d)]
        for f in files:
            p = Path(base) / f
            if f.lower() not in {"thumbs.db", "desktop.ini"} and plain(p):
                st = p.stat()
                yield {
                    "path": p.relative_to(folder).as_posix(),
                    "size": st.st_size,
                    "mtime": int(st.st_mtime),
                    "stamp": str(st.st_mtime_ns),
                }


def rank(f):
    s = f["path"]
    e = ext(s)
    return (
        "/" in s,
        (
            0
            if e in ("zip", "rar", "7z", "001", "002", "003")
            else (
                1
                if e
                in ("unitypackage", "blend", "unity", "vrm", "fbx", "psd", "mp3", "wav")
                else 2
            )
        ),
        s.casefold(),
    )


def preview(row):
    if "R18" in row["name"]:
        return None

    def score(f):
        s = f["path"].lower()
        return (
            0 if "preview" in s or "cover" in s or "封面" in s else 1,
            s.count("/"),
            0 if "fumo.png" in s or re.match(r"^\d{7}\.", s) else 1,
            1 if "副本" in s or "(1)" in s else 0,
            len(s),
            s,
        )

    pics = [
        f
        for f in row["files"]
        if ext(f["path"]) in PICS
        and not re.search(
            "闲鱼|albedo|textures?/|uvmap|readme|_normal|_mask|/work/|^work/|/icon/|/png/|^png/|/fbx/|ライセンス|使用说明|互转|_backup|kaihen_tips|howto",
            f["path"],
            re.I,
        )
        and f["size"] < 40000000
    ]
    if not pics:
        return None
    return min(pics, key=score)


@contextmanager
def import_guard():
    """Share the ID allocator with the out-of-process import skill."""
    import msvcrt

    with (DATA / "allocation.lock").open("a+b") as f:
        f.seek(0)
        try:
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError as exc:
            raise ValueError("资源库正在写入，请稍后重试。") from exc
        try:
            yield
        finally:
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)


def with_imports(base, extra):
    if not extra:
        return base
    return {
        **extra,
        **base,
        "alias": " ".join(filter(None, (base.get("alias"), extra.get("alias")))),
        "sources": list(dict.fromkeys(base.get("sources", []) + extra["sources"])),
        "models": {**extra["models"], **base.get("models", {})},
        "files": {**base.get("files", {}), **extra["files"]},
        "issue": " ".join(filter(None, (base.get("issue"), extra.get("issue")))),
    }


def initialize():
    """Create empty directories without modifying any existing catalog or files."""
    for folder in (
        DATA,
        CACHE,
        APP / "work",
        APP / INBOX_NAME,
        *(ROOT / z for z in ZONES),
    ):
        if folder.resolve() != folder or not plain(folder):
            raise ValueError(f"Invalid directory: {folder}")
        folder.mkdir(exist_ok=True, parents=True)


class Catalog:
    def __init__(self):
        initial = DATA / "initial.json"
        self.base = read(initial) if initial.exists() else {}
        self.settings = DATA / "metadata.json"
        self.meta = read(self.settings) if self.settings.exists() else {}
        self.lock = threading.RLock()
        self.refresh()

    def save(self):
        if self.settings.exists():
            shutil.copyfile(self.settings, DATA / "metadata.previous.json")
        write(self.settings, self.meta)

    def refresh(self):
        with self.lock:
            index = DATA / "imported.json"
            self.imported = read(index) if index.exists() else {}
            rows = {}
            warn = []
            for z in ZONES:
                if not (ROOT / z).is_dir():
                    raise ValueError("找不到分区 " + z)
                for p in inside(ROOT / z).iterdir():
                    if not plain(p) or p.name.lower() in ("desktop.ini", "thumbs.db"):
                        continue
                    m = re.fullmatch(r"([1-9]\d{0,8})[ _.-]+(.+)", p.name)
                    if not p.is_dir() or not m:
                        warn.append("未按编号建档 · " + z + " / " + p.name)
                        continue
                    i = m[1]
                    if i in rows:
                        raise ValueError(
                            "发现重复编号 #" + i + "，请先更正文件夹名称。"
                        )
                    extra = self.imported.get(i, {})
                    orig = with_imports(self.base.get(i, {}), extra)
                    edit = self.meta.get(i, {})
                    fs = sorted(discover(p), key=rank)
                    paths = orig.get("files", {})
                    for f in fs:
                        f["old"] = paths.get(f["path"], "")
                    ms = dict(orig.get("models", {}))
                    if "models" in edit:
                        ms = edit["models"].copy()
                    else:
                        for f in fs:
                            if not f["old"] and ext(f["path"]) in FORMATS:
                                for model in order(recognize(Path(f["path"]).name)):
                                    ms.setdefault(model, "新增文件名")
                    if not orig and not ms and "models" not in edit and z == "Avatar":
                        ms.update({name: "资源名" for name in order(recognize(m[2]))})
                    originals = set(paths)
                    missing = len(originals - {f["path"] for f in fs})
                    flags = [orig.get("issue", "")]
                    if missing:
                        flags.append(str(missing) + " 个原文件已更名或移出。")
                    if not fs:
                        flags.append("空目录，等待放入文件。")
                    row = dict(
                        id=int(i),
                        zone=z,
                        cat=edit.get("cat", orig.get("cat", "其他")),
                        name=edit.get("name", m[2]),
                        folder=p.relative_to(ROOT).as_posix(),
                        alias=orig.get("alias", ""),
                        models=ms,
                        files=fs,
                        sources=orig.get("sources", ["手动录入"]),
                        issue=" ".join(filter(None, flags)),
                        fav=bool(edit.get("fav")),
                        notes=edit.get("notes", ""),
                        size=sum(f["size"] for f in fs),
                        count=len(fs),
                        date=max(
                            (f["mtime"] for f in fs), default=int(p.stat().st_mtime)
                        ),
                        formats=sorted(
                            {
                                FORMATS[ext(f["path"])]
                                for f in fs
                                if ext(f["path"]) in FORMATS
                            }
                        ),
                    )
                    if not row["formats"] and any(ext(f["path"]) in PICS for f in fs):
                        row["formats"] = ["图片"]
                    pic = preview(row)
                    if "cover" in extra:
                        pic = next((f for f in fs if f["path"] == extra["cover"]), None)
                        if not pic:
                            pic = preview(
                                {
                                    **row,
                                    "files": [
                                        f
                                        for f in fs
                                        if Path(f["path"]).stem.lower()
                                        in {"cover", "preview", "封面"}
                                    ],
                                }
                            )
                    row["cover"] = pic["path"] if pic else ""
                    row["rev"] = pic["stamp"] if pic else ""
                    row["keywords"] = " ".join(
                        dict.fromkeys(
                            [Path(f["path"]).name for f in fs]
                            + [
                                part
                                for old in paths.values()
                                for part in old.split("/")[:-1]
                                if re.search(r"\d{2}", part)
                            ]
                            + [k for k, v in aliases.items() if v in ms]
                        )
                    )
                    row["sensitive"] = bool(
                        re.search(
                            r"R18|NSFW|R-18", row["name"] + " " + row["keywords"], re.I
                        )
                    )
                    if row["sensitive"]:
                        row["cover"] = ""
                    rows[i] = row
            for i in self.base.keys() - rows.keys():
                warn.append("缺少原目录 · " + self.base[i]["folder"])
            for i in self.imported.keys() - rows.keys() - self.base.keys():
                warn.append("缺少入库目录 · " + self.imported[i]["folder"])
            self.rows = rows
            self.warn = warn
            self.snapshot = None

    def item(self, i):
        if str(i) not in self.rows:
            raise ValueError("找不到该资源，请刷新。")
        return self.rows[str(i)]

    def change(self, op, payload):
        with self.lock, (
            import_guard() if op in {"add", "edit", "favorite"} else nullcontext()
        ):
            if op == "refresh":
                self.refresh()
                return {}
            if op == "root":
                os.startfile(str(inside(ROOT)))
                return {}
            if op != "add":
                row = self.item(payload["id"])
                i = str(row["id"])
                folder = ROOT / row["folder"]
                if op == "open":
                    inside(folder)
                    if "file" in payload:
                        f = next(
                            (f for f in row["files"] if f["path"] == payload["file"]),
                            None,
                        )
                        if not f:
                            raise ValueError("文件未收录。")
                        q = inside(folder / f["path"])
                        if not q.is_file():
                            raise ValueError("文件已移出。")
                        subprocess.Popen(
                            [
                                str(Path(os.environ["WINDIR"]) / "explorer.exe"),
                                "/select,",
                                str(q),
                            ]
                        )
                    else:
                        os.startfile(str(folder))
                    return {}
                if op == "favorite":
                    val = bool(payload["value"])
                    self.meta.setdefault(i, {})["fav"] = val
                    self.save()
                    row["fav"] = val
                    self.snapshot = None
                    return {"fav": val}
            if op not in ("edit", "add"):
                raise ValueError("不支持的操作。")
            name = payload["name"].strip()
            cat = payload["cat"]
            notes = payload["notes"].strip()
            if (
                not name
                or len(name) > 75
                or re.search(r'[<>:"/\\|?*\x00-\x1f]|\.$', name)
            ):
                raise ValueError("名称为空、过长或含有 Windows 不允许的字符。")
            if cat not in KINDS or len(notes) > 1000:
                raise ValueError("请检查分类和备注。")
            models = list(
                dict.fromkeys(
                    s for s in re.split(r"[,，、/\s]+", payload["models"].strip()) if s
                )
            )
            if len(models) > 100 or any(len(s) > 60 for s in models):
                raise ValueError("适配模型名称过长。")
            if op == "add":
                self.refresh()
                zone = payload["zone"]
                if zone not in ZONES:
                    raise ValueError("请选择分区。")
                i = str(
                    max(
                        map(
                            int,
                            set(self.base)
                            | set(self.rows)
                            | set(self.meta)
                            | set(self.imported),
                        ),
                        default=0,
                    )
                    + 1
                )
                folder = inside(ROOT / zone) / (i + " " + name)
                folder.mkdir()
            meta = self.meta.setdefault(i, {})
            meta.update(name=name, cat=cat, notes=notes)
            if (
                op == "edit"
                and set(models) != set(row["models"])
                or op == "add"
                and models
            ):
                meta["models"] = {
                    s: row["models"].get(s, "手动标注") if op == "edit" else "手动标注"
                    for s in models
                }
            self.save()
            self.refresh()
            return dict(id=int(i))

    def listing(self):
        with self.lock:
            if self.snapshot is None:
                self.snapshot = json.dumps(
                    dict(
                        items=[
                            {k: v for k, v in r.items() if k != "files"}
                            for r in sorted(self.rows.values(), key=lambda r: r["id"])
                        ],
                        categories=KINDS,
                        zones=ZONES,
                        warnings=self.warn,
                        root=str(ROOT),
                    ),
                    ensure_ascii=False,
                    separators=(",", ":"),
                ).encode()
            return self.snapshot

    def thumb(self, i):
        row = self.item(i)
        if not row["cover"]:
            return None
        p = inside(ROOT / row["folder"] / row["cover"])
        dest = CACHE / (str(i) + "-" + row["rev"] + ".webp")
        if dest.exists():
            return dest.read_bytes()
        with Image.open(p) as im:
            if im.width * im.height > 45000000:
                return None
            im.thumbnail((640, 640))
            view = ImageOps.exif_transpose(im)
            out = BytesIO()
            view.save(out, "WEBP", quality=86, method=3)
            data = out.getvalue()
            tmp = dest.with_suffix("." + secrets.token_hex(5) + ".tmp")
            tmp.write_bytes(data)
            os.replace(tmp, dest)
            return data


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(self, body, typ="application/json; charset=utf-8", code=200):
        if not isinstance(body, bytes):
            body = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code)
        for h, v in {
            "Content-Type": typ,
            "Content-Length": str(len(body)),
            "X-Content-Type-Options": "nosniff",
            "Cache-Control": (
                "private, max-age=3600" if typ == "image/webp" else "no-store"
            ),
            "Content-Security-Policy": "default-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'; form-action 'self'",
            "Referrer-Policy": "no-referrer",
            "Cross-Origin-Resource-Policy": "same-origin",
        }.items():
            self.send_header(h, v)
        self.end_headers()
        self.wfile.write(body)

    def handle_req(self, post):
        path = urlsplit(self.path).path
        if self.headers.get("Host") != HOST or self.headers.get(
            "Sec-Fetch-Site"
        ) not in [None, "same-origin", "none"]:
            return self.send({}, code=403)
        if post and (
            self.headers.get("X-Library") != TOKEN
            or self.headers.get("Origin") != URL
            or self.headers.get_content_type() != "application/json"
        ):
            return self.send({}, code=403)
        self.server.last = time.monotonic()
        if path == "/health":
            return self.send({"app": "VRC-Library", "version": 3})
        if post:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= 24000:
                raise ValueError("请求大小有误。")
            obj = json.loads(self.rfile.read(size))
            return self.send(lib.change(path.removeprefix("/api/"), obj))
        if path in ("/", "/ui.css", "/ui.js", "/i18n.js", "/symbol.svg"):
            f = WEB / ("index.html" if path == "/" else path[1:])
            content = f.read_bytes()
            if path == "/":
                content = content.replace(b"__TOKEN__", TOKEN.encode())
            return self.send(
                content,
                {
                    "/": "text/html; charset=utf-8",
                    "/ui.css": "text/css; charset=utf-8",
                    "/ui.js": "text/javascript; charset=utf-8",
                    "/i18n.js": "text/javascript; charset=utf-8",
                    "/symbol.svg": "image/svg+xml",
                }[path],
            )
        if path == "/api/list":
            return self.send(lib.listing())
        m = re.fullmatch("/(filelist|cover)/([0-9]+)", path)
        if m:
            if m[1] == "filelist":
                return self.send(lib.item(m[2])["files"])
            view = lib.thumb(m[2])
            if view:
                return self.send(view, "image/webp")
        self.send({}, code=404)

    def run_route(self, post):
        try:
            self.handle_req(post)
        except (ConnectionError, BrokenPipeError):
            pass
        except (ValueError, KeyError, TypeError, FileExistsError) as ex:
            self.send({"error": str(ex)}, code=400)
        except Exception:
            logging.exception("request failed")
            self.send({"error": "操作失败，请检查目录和运行日志。"}, code=500)

    def do_GET(self):
        self.run_route(False)

    def do_POST(self):
        self.run_route(True)


class Server(ThreadingHTTPServer):
    request_queue_size = 64
    daemon_threads = True


def run():
    global lib
    initialize()
    try:
        server = Server(("127.0.0.1", PORT), Handler)
    except OSError:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(
            URL + "/health", timeout=5
        ) as r:
            if json.load(r).get("app") != "VRC-Library":
                raise
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(
            URL + "/api/list", timeout=10
        ) as r:
            if Path(json.load(r)["root"]) != ROOT:
                raise ValueError(
                    "Another library uses this port. Set a different port in config.json."
                )
        if "--quiet" not in sys.argv:
            webbrowser.open(URL)
        return
    lib = Catalog()
    server.last = time.monotonic()
    server.timeout = 10
    print(f"VRC-Resources-Manager · {URL}", flush=True)
    if "--quiet" not in sys.argv:
        webbrowser.open(URL)
    logging.info("ready %d", len(lib.rows))
    with server:
        while time.monotonic() - server.last < 1800:
            server.handle_request()


if __name__ == "__main__":
    try:
        run()
    except Exception as exc:
        logging.exception("startup failed")
        if "--quiet" in sys.argv:
            raise
        import ctypes

        ctypes.windll.user32.MessageBoxW(
            0,
            "VRC-Resources-Manager · See manager.log\n" + str(exc),
            "VRC-Resources-Manager",
            16,
        )

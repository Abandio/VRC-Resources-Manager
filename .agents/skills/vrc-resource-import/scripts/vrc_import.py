"""VRChat resource intake for VRC-Resources-Manager (Windows / Python 3.12)."""

import argparse, json, re, sys, urllib.request
from pathlib import Path
from intake import lib, scan, check, safe
from transfer import apply, verify, undo, load_run, nextid


def show(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=2))


def refresh(c):
    http = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with http.open(lib.URL + "/health", timeout=3) as r:
            info = json.load(r)
        if info.get("app") != "VRC-Library":
            return "本地端口为其他程序占用"
        if info["version"] < 2:
            return "旧服务正在运行，请关闭旧服务后用Start.cmd 重启"
        with http.open(lib.URL + "/api/list", timeout=15) as r:
            check(
                Path(json.load(r)["root"]) == lib.ROOT, "Different library on this port"
            )
        with http.open(lib.URL + "/", timeout=3) as r:
            token = re.search('name="token" content="([^"]+)"', r.read().decode())[1]
        request = urllib.request.Request(
            lib.URL + "/api/refresh",
            b"{}",
            {"X-Library": token, "Content-Type": "application/json", "Origin": lib.URL},
            method="POST",
        )
        with http.open(request, timeout=45) as r:
            r.read()
        with http.open(lib.URL + "/api/list", timeout=45) as r:
            rows = json.load(r)
        check(Path(rows["root"]) == lib.ROOT, "服务使用不同的库")
        check(rows == json.loads(c.listing()), "服务索引不一致，请刷新或检查手动编辑")
        return "服务清单已核对，已打开的页面点刷新"
    except urllib.error.URLError as ex:
        if isinstance(ex.reason, ConnectionRefusedError):
            return "服务未启动，下次启动自动读取"
        return "服务连接异常 " + str(ex)
    except Exception as ex:
        return "请核对服务 " + str(ex)


def status(c, sync):
    r = dict(
        total=len(c.rows),
        zones={z: sum(row["zone"] == z for row in c.rows.values()) for z in lib.ZONES},
        files=sum(r["count"] for r in c.rows.values()),
        covers=sum(bool(r["cover"]) for r in c.rows.values()),
        next_id=nextid(c),
        warnings=c.warn,
    )
    if sync:
        r["server"] = refresh(c)
    return r


def run():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scan", help="Scan without moving files")
    s.add_argument("--source", type=Path, action="append", default=[])
    s.add_argument(
        "--unit", action="store_true", help="Treat each source directory as one item"
    )
    s.add_argument("--out", type=Path)
    for name in ("check", "apply"):
        sub.add_parser(name).add_argument("plan", type=Path)
    sub.add_parser("undo").add_argument("batch")
    v = sub.add_parser("verify")
    v.add_argument("batch", nargs="?")
    v.add_argument("--refresh", action="store_true")
    q = sub.add_parser("find")
    q.add_argument("query")
    a = p.parse_args()
    lib.initialize()
    if a.cmd == "scan":
        plan = scan(a.source, a.unit)
        if a.out:
            dest = a.out.absolute()
            check(
                dest.suffix == ".json" and dest.parent == safe(lib.APP / "work"),
                "请在管理器 work 下创建新 JSON",
            )
            with dest.open("x", encoding="utf8") as f:
                json.dump(plan, f, ensure_ascii=False, indent=2)
            show(
                dict(plan=str(dest), groups=len(plan["items"]), skipped=plan["skipped"])
            )
        else:
            show(plan)
    elif a.cmd in ("check", "apply"):
        batch, record = apply(
            json.loads(safe(a.plan).read_text(encoding="utf-8-sig")), a.cmd == "check"
        )
        report = {k: record[k] for k in ("items", "duplicates", "held", "skipped")}
        report.update(
            batch=batch,
            move=sum(t["mode"] == "move" for t in record["ops"]),
            copy=sum(t["mode"] == "copy" for t in record["ops"]),
        )
        if a.cmd == "check":
            report["operations"] = [
                (t["mode"], t["src"], t["dst"]) for t in record["ops"]
            ]
        if batch:
            report.update(status(lib.Catalog(), True))
        show(report)
    elif a.cmd == "verify":
        c = verify(load_run(a.batch)[1]) if a.batch else lib.Catalog()
        show(status(c, a.refresh))
    elif a.cmd == "undo":
        show(status(undo(a.batch), True))
    elif a.cmd == "find":
        q = a.query.casefold()
        rows = lib.Catalog().rows.values()
        show(
            [
                {
                    k: r[k]
                    for k in (
                        "id",
                        "folder",
                        "zone",
                        "name",
                        "cat",
                        "models",
                        "cover",
                        "issue",
                    )
                }
                for r in rows
                if (
                    q == "#" + str(r["id"])
                    or q
                    in " ".join(
                        [r["name"], r["alias"], r["keywords"], r["notes"], *r["models"]]
                    ).casefold()
                )
            ]
        )


if __name__ == "__main__":
    try:
        run()
    except (ValueError, KeyError, OSError, TypeError) as e:
        print("未完成 ·", e, file=sys.stderr)
        sys.exit(1)

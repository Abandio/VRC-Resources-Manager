"""Prepare a complete transaction, then move/copy only the approved source files."""

from collections import defaultdict
import copy, os, re, secrets, shutil, time
from pathlib import Path
import preview
from intake import (
    lib,
    check,
    safe,
    sha,
    signature,
    inventory,
    snapshot,
    digest,
    booth_map,
    key,
    PART,
    PACK,
    CODE,
    GENERIC,
)


def valid(name):
    check(
        isinstance(name, str)
        and 0 < len(name) <= 75
        and name == name.strip(" .")
        and not re.search(r'[<>:"/\\|?*\x00-\x1f]', name)
        and not Path(name).is_reserved(),
        f"非法名称 {name!r}",
    )
    check(
        not CODE.fullmatch(name) and not GENERIC.fullmatch(name),
        f"请先识别资源名 {name}",
    )


def under(folder, relative):
    p = folder / relative
    check(
        p.is_relative_to(folder)
        and ".." not in p.parts
        and p.resolve() == p
        and lib.plain(p),
        f"目标越界或包含链接 {p}",
    )
    return p


def nextid(c):
    return 1 + max(
        map(int, set(c.rows) | set(c.base) | set(c.meta) | set(c.imported)), default=0
    )


def index():
    return lib.DATA / "imported.json"


def logs():
    return lib.DATA / "import-runs"


def prepare(plan):
    c = lib.Catalog()
    check(
        plan["root"] == str(lib.ROOT)
        and plan["format"] == 1
        and plan["catalog"] == snapshot(c),
        "资源库已改变，请重新扫描",
    )
    files, _ = inventory(plan["sources"], plan["unit"])
    check(digest(files) == plan["inventory"], "来源已改变，请重新扫描")
    after = copy.deepcopy(c.imported)
    new_id = nextid(c)
    work, dups, changed, seen, held = [], [], [], set(), []
    product = booth_map(c)
    named = defaultdict(set)
    for i, r in c.rows.items():
        named[(r["zone"], key(r["name"]))].add(i)
    targets = set()
    for g in plan["items"]:
        if g.get("skip"):
            held.append(g["name"])
            continue
        check(g["files"] and isinstance(g["files"], list), "资源缺少文件")
        incoming = []
        for path in g["files"]:
            check(path in files and path not in seen, f"文件重复或不在本次来源 {path}")
            seen.add(path)
            incoming.append(files[path])
        name, zone, cat = g["name"], g["zone"], g["cat"]
        check(zone in lib.ZONES and cat in lib.KINDS, "分区或分类错误")
        check(
            isinstance(g["models"], list)
            and all(
                isinstance(m, str) and 0 < len(m.strip()) <= 60 for m in g["models"]
            ),
            "适配模型格式错误",
        )
        booth = str(g.get("booth") or "")
        check(not booth or re.fullmatch(r"[1-9]\d{0,9}", booth), "BOOTH 商品号应为数字")
        target = str(g.get("target") or "")
        matches = named[(zone, key(name))]
        if booth and product[booth]:
            check(
                target in product[booth],
                "商品号已对应现有条目，请核实 target " + str(product[booth]),
            )
        if target:
            if booth:
                known = {b for b, ids in product.items() if target in ids}
                check(not known or booth in known, "目标已有不同 BOOTH 商品号")
            row = c.item(target)
            check(
                row["zone"] == zone and row["name"] == name and row["cat"] == cat,
                "合并时 name、zone、cat 需与目标一致",
            )
            i = target
            folder = safe(lib.ROOT / row["folder"])
            old_cover = row["cover"]
        else:
            valid(name)
            check(not matches, f"同名候选 {name} · {matches}，请合并或明确区分名称")
            i = str(new_id)
            new_id += 1
            check(len(i) <= 9, "编号超出范围")
            folder = under(safe(lib.ROOT / zone), i + " " + name)
            check(not folder.exists(), "新目录已存在")
            old_cover = ""
        check(i not in targets, "同一编号应合并为一个计划项")
        targets.add(i)
        matches.add(i)
        if booth:
            product[booth].add(i)
        relfolder = folder.relative_to(lib.ROOT).as_posix()
        record = copy.deepcopy(
            after.get(
                i,
                dict(
                    folder=relfolder,
                    cat=cat,
                    models={},
                    files={},
                    sources=["自动入库"],
                    alias="",
                ),
            )
        )
        check(
            not (booth and record.get("booth") and booth != record["booth"]),
            "原商品号不同",
        )
        if booth:
            record["booth"] = booth
            if "BOOTH" not in record["sources"]:
                record["sources"].append("BOOTH")
        aliases = [
            record["alias"],
            booth,
            *g.get("codes", []),
            *[Path(f["top"]).name for f in incoming],
        ]
        record["alias"] = " ".join(dict.fromkeys(a for a in aliases if a))
        record["folder"] = relfolder
        record["origins"] = sorted(
            set(record.get("origins", []))
            | {
                digest(f["top"].casefold())
                for f in incoming
                if f["mode"] == "copy" or g.get("copy")
            }
        )
        if target and i not in c.base and i not in c.imported:
            record["sources"] = list(dict.fromkeys(row["sources"] + record["sources"]))
            if "models" not in c.meta.get(i, {}):
                record["models"].update(row["models"])
        if g.get("issue"):
            record["issue"] = g["issue"]
        for m in g["models"]:
            record["models"].setdefault(
                m, g.get("evidence") or "入库核对 · 名称与包内路径"
            )
        record["cover"] = old_cover
        tasks = []
        occupied = {}
        sizes = defaultdict(list)
        if target:
            for f in row["files"]:
                dest = under(folder, f["path"])
                occupied[dest] = dest
                sizes[f["size"]].append(dest)
        project = any(
            Path(f["path"]).suffix.lower()
            in (
                ".blend",
                ".blend1",
                ".blend2",
                ".blend3",
                ".unity",
                ".meta",
                ".prefab",
                ".obj",
                ".gltf",
            )
            for f in incoming
        )
        stable = project or any(PART.search(f["path"]) for f in incoming)

        # Never break references in projects, or rename part of a split archive.
        def add(src, relative, mode, stat, old):
            check(signature(safe(src)) == stat, f"来源已变化 {src}")
            h = sha(src)
            dest = under(folder, relative)
            if dest in occupied and sha(occupied[dest]) == h:
                dups.append([str(src), str(dest)])
                return dest
            if not stable and PACK.search(src.name):
                for other in sizes[stat[0]]:
                    if sha(occupied[other]) == h:
                        dups.append([str(src), str(other)])
                        return other
            if dest in occupied:
                check(
                    not stable,
                    f"工程或分卷同名冲突 {dest}，请保留完整相对路径并分组处理",
                )
                n = 2
                while dest in occupied:
                    dest = under(
                        folder,
                        Path(relative).with_name(
                            f"{Path(relative).stem}（副本{n}）{Path(relative).suffix}"
                        ),
                    )
                    if dest in occupied and sha(occupied[dest]) == h:
                        dups.append([str(src), str(dest)])
                        return dest
                    n += 1
            check(
                not dest.exists()
                and len(str(dest)) < 260
                and not any(p.is_file() for p in dest.parents),
                f"不可用目标 {dest}",
            )
            occupied[dest] = src
            sizes[stat[0]].append(dest)
            tasks.append(
                dict(src=str(src), dst=str(dest), mode=mode, stat=stat, sha256=h, id=i)
            )
            record["files"][dest.relative_to(folder).as_posix()] = old
            return dest

        for f in incoming:
            src = Path(f["path"])
            top = Path(f["top"])
            rel = f["rel"] if project or not PACK.search(src.name) else src.name
            if g.get("keep_tree"):
                rel = f["rel"]
            old = src.relative_to(top.parent).as_posix()
            dest = add(src, rel, "copy" if g.get("copy") else f["mode"], f["stat"], old)
            if (
                not old_cover
                and not g.get("cover")
                and src.stem.lower() in ("cover", "preview", "封面")
                and lib.ext(src.name) in lib.PICS
                and f["stat"][0] < preview.LIMIT
            ):
                try:
                    preview.inspect(src.read_bytes())
                except Exception:
                    continue
                record["cover"] = dest.relative_to(folder).as_posix()
        if not old_cover and g.get("cover"):
            pic, meta = preview.load(g["cover"])
            check(
                not meta.get("booth") or (booth and meta["booth"] == booth),
                "主图商品号不匹配",
            )
            dest = add(pic, "cover" + pic.suffix, "copy", signature(pic), meta["ref"])
            record["cover"] = dest.relative_to(folder).as_posix()
            record["preview"] = meta
        if tasks:
            after[i] = record
            work += tasks
            changed.append(
                dict(
                    id=i,
                    folder=relfolder,
                    new=not target,
                    name=name,
                    zone=zone,
                    cat=cat,
                    models=g["models"],
                    count=len(tasks),
                    cover=record["cover"],
                    manual_models="models" in c.meta.get(i, {}),
                )
            )
    check(
        seen.union(*(set(g["files"]) for g in plan["items"] if g.get("skip")))
        == set(files),
        "有遗漏文件，请显式标为 skip",
    )
    # No new file may double as another destination's directory.
    paths = {Path(t["dst"]) for t in work}
    check(
        len(paths) == len(work)
        and not any(paths.intersection(p.parents) for p in paths),
        "文件和目录名冲突",
    )
    run = dict(
        root=str(lib.ROOT),
        state="pending",
        before=c.imported,
        after=digest(after),
        items=changed,
        ops=work,
        duplicates=dups,
        held=held,
        skipped=plan.get("skipped", []),
    )
    return run, after


def verify(run):
    c = lib.Catalog()
    check(digest(c.imported) == run["after"], "入库索引已变化")
    for t in run["ops"]:
        p = safe(Path(t["dst"]))
        check(sha(p) == t["sha256"], f"文件校验失败 {p}")
    for g in run["items"]:
        r = c.item(g["id"])
        check(
            all(r[k] == g[k] for k in ("name", "zone", "cat", "folder")),
            f"索引不一致 {g}",
        )
        rel = {f["path"] for f in r["files"]}
        check(
            {
                Path(op["dst"]).relative_to(lib.ROOT / r["folder"]).as_posix()
                for op in run["ops"]
                if op["id"] == g["id"]
            }
            <= rel,
            f"存在缺失文件 #{g['id']}",
        )
        if "models" not in c.meta.get(g["id"], {}):
            check(set(g["models"]) <= set(r["models"]), "适配信息缺失")
    return c


def undo_files(ops, dirs):
    for op in reversed(ops):
        src, dst = Path(op["src"]), Path(op["dst"])
        check(sha(safe(dst)) == op["sha256"], f"不可回退已修改文件 {dst}")
        if op["mode"] == "move":
            check(
                not src.exists() and src.resolve() == src, f"原路径已被占用或变更 {src}"
            )
            src.parent.mkdir(parents=True, exist_ok=True)
            os.rename(dst, src)
        else:
            check(sha(safe(src)) == op["sha256"], f"保留副本，原文件已变化 {src}")
            dst.unlink()
    for folder in sorted(
        set(map(Path, dirs)), key=lambda p: len(p.parts), reverse=True
    ):
        if folder.exists() and not any(folder.iterdir()):
            lib.inside(folder).rmdir()


def apply(plan, dry=False):
    with lib.import_guard():
        run, after = prepare(plan)
        if not run["ops"] or dry:
            return None, run
        logs().mkdir(exist_ok=True)
        safe(logs())
        batch = time.strftime("%Y%m%d-%H%M%S-") + secrets.token_hex(4)
        log = logs() / (batch + ".json")
        dirs = {
            str(d)
            for op in run["ops"]
            for d in Path(op["dst"]).parents
            if not d.exists()
        }
        run["dirs"] = sorted(dirs)
        lib.write(log, run)
        done = []
        try:
            for t in run["ops"]:
                src, dst = Path(t["src"]), Path(t["dst"])
                check(signature(safe(src)) == t["stat"], f"计划过期 {src}")
                dst.parent.mkdir(parents=True, exist_ok=True)
                lib.inside(dst.parent)
                if t["mode"] == "move":
                    check(
                        os.name == "nt" and not dst.exists(),
                        "仅支持 Windows 无覆盖移动",
                    )
                    os.rename(src, dst)
                else:
                    with src.open("rb") as inp, dst.open("xb") as out:
                        try:
                            shutil.copyfileobj(inp, out, 2**20)
                        except BaseException:
                            out.close()
                            dst.unlink()
                            raise
                    done.append(t)
                    shutil.copystat(src, dst)
                    continue
                done.append(t)
            # Remove only emptied directories that contained files actually moved.
            emptied = set()
            for t in done:
                if t["mode"] != "move":
                    continue
                parent = Path(t["src"]).parent
                boundaries = {
                    lib.APP / lib.INBOX_NAME,
                    lib.ROOT,
                    *(lib.ROOT / z for z in lib.ZONES),
                    *(lib.APP / lib.INBOX_NAME / z for z in lib.ZONES),
                }
                while parent not in boundaries and (
                    parent.is_relative_to(lib.ROOT)
                    or parent.is_relative_to(lib.APP / lib.INBOX_NAME)
                ):
                    emptied.add(parent)
                    parent = parent.parent
            for d in sorted(emptied, key=lambda p: len(p.parts), reverse=True):
                if d.exists() and not any(safe(d).iterdir()):
                    d.rmdir()
            lib.write(index(), after)
            verify(run)
            run["state"] = "committed"
            lib.write(log, run)
        except BaseException:
            if index().exists() and digest(lib.read(index())) != digest(run["before"]):
                lib.write(index(), run["before"])
            undo_files(done, dirs)
            run["state"] = "rolled_back"
            lib.write(log, run)
            raise
        return batch, run


def load_run(batch):
    check(re.fullmatch(r"\d{8}-\d{6}-[0-9a-f]{8}", batch), "批次格式错误")
    log = safe(logs() / (batch + ".json"))
    run = lib.read(log)
    check(
        run["state"] == "committed" and run["root"] == str(lib.ROOT),
        "批次不在当前库或未提交",
    )
    return log, run


def undo(batch):
    with lib.import_guard():
        log, run = load_run(batch)
        c = verify(run)
        for g in run["items"]:
            if g["new"]:
                check(g["id"] not in c.meta, "新增条目已有手动编辑，请保留")
                actual = {f["path"] for f in c.item(g["id"])["files"]}
                check(
                    actual == set(c.imported[g["id"]]["files"]),
                    "新增目录中有其他文件，请保留",
                )
        for t in run["ops"]:
            p = lib.inside(Path(t["dst"]))
            root = lib.ROOT / c.item(t["id"])["folder"]
            check(
                p.is_relative_to(root)
                and p.relative_to(root).as_posix() in c.imported[t["id"]]["files"],
                "回退范围异常",
            )
            src = Path(t["src"])
            if t["mode"] == "move":
                check(
                    (
                        src.is_relative_to(lib.ROOT)
                        or src.is_relative_to(lib.APP / lib.INBOX_NAME)
                    )
                    and not src.exists()
                    and src.resolve() == src,
                    f"原路径不可恢复 {src}",
                )
            else:
                check(sha(safe(src)) == t["sha256"], f"副本的来源已修改或缺失 {src}")
        run["state"] = "undoing"
        lib.write(log, run)
        undo_files(run["ops"], run["dirs"])
        lib.write(index(), run["before"])
        run["state"] = "undone"
        lib.write(log, run)
        return lib.Catalog()

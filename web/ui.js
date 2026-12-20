"use strict";
const $ = (s) => document.getElementById(s);
const paths = {
  grid: "M4 3h5a1 1 0 0 1 1 1v5a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1Zm11 0h5a1 1 0 0 1 1 1v5a1 1 0 0 1-1 1h-5a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1ZM4 14h5a1 1 0 0 1 1 1v5a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1v-5a1 1 0 0 1 1-1Zm11 0h5a1 1 0 0 1 1 1v5a1 1 0 0 1-1 1h-5a1 1 0 0 1-1-1v-5a1 1 0 0 1 1-1Z",
  list: "M8 5h13M8 12h13M8 19h13M3 5h.3M3 12h.3M3 19h.3",
  person:
    "M16 8a4 4 0 1 1-8 0 4 4 0 0 1 8 0ZM4 21v-1a6 6 0 0 1 6-6h4a6 6 0 0 1 6 6v1",
  globe:
    "M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0ZM2 12h20M12 2C6 7 6 17 12 22c6-5 6-15 0-20Z",
  pen: "M4 16 17 3a2 2 0 0 1 3 0l1 1a2 2 0 0 1 0 3L8 20l-5 1zM15 5l4 4M14 21h7",
  star: "m12 2 3 6.5 7 1-5.1 5 .95 7L12 18l-6 3.5 1-7-5-5 7-1z",
  warn: "M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0ZM12 7v6m0 4h.01",
  drive:
    "M4 5q.4-1 2-1h12q1.6 0 2 1l2 10v4a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1v-4ZM2 14h20M6 17h.1M10 17h.1",
  arrow: "M6 18 18 6M7 6h11v11",
  menu: "M3 6h18M3 12h18M3 18h18",
  search: "M18 10.5a7.5 7.5 0 1 1-15 0 7.5 7.5 0 0 1 15 0ZM16 16l5 5",
  refresh:
    "M21 4v6h-6M3 20v-6h6M4 9a8.5 8.5 0 0 1 14-4l3 5M3 14l3 5a8.5 8.5 0 0 0 14-4",
  plus: "M5 12h14M12 5v14",
  sort: "M7 4v16m-4-4 4 4 4-4M17 20V4m-4 4 4-4 4 4",
  layers: "m12 3 10 5-10 5L2 8zM2 12l10 5 10-5M2 16l10 5 10-5",
  file: "M5 2h9l5 5v15H5zM14 2v6h5M9 13h6M9 17h4",
  tag: "M3 4a1 1 0 0 1 1-1h8l10 10-9 9L3 12ZM8 8h.1",
  box: "M12 2 3 7v10l9 5 9-5V7zM3 7l9 5 9-5M12 12v10M7.5 4.5l9 5",
  x: "M6 6l12 12M6 18 18 6",
  folder:
    "M2 6a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2zM2 10h20",
  right: "m9 6 6 6-6 6",
  copy: "M8 8h13v13H8zM16 5V3H3v13h2",
  shirt: "m3 6 6-3q3 4 6 0l6 3 1 5-4 1v9H6v-9l-4-1z",
  music:
    "M9 18V5l12-3v13M9 18a3 3 0 1 1-6 0 3 3 0 0 1 6 0ZM21 15a3 3 0 1 1-6 0 3 3 0 0 1 6 0Z",
};
const icon = (k) =>
  '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="' +
  paths[k] +
  '"/></svg>';
document
  .querySelectorAll("[data-icon]")
  .forEach((el) => (el.innerHTML = icon(el.dataset.icon)));
function esc(v) {
  return String(v ?? "").replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
}
function size(b) {
  const i = Math.min(4, Math.max(0, Math.floor(Math.log2(b || 1) / 10)));
  return (
    (b / 1024 ** i).toFixed(i > 0 ? 1 : 0) +
    " " +
    ["B", "KiB", "MiB", "GiB", "TiB"][i]
  );
}
function norm(s) {
  return s
    .normalize("NFKC")
    .toLowerCase()
    .replace(/[\s_\-·&.]+/gu, "");
}
const regions = [
  ["all", "全部资源", "grid"],
  ["Avatar", "Avatar", "person"],
  ["World", "World", "globe"],
  ["自制", "自制", "pen"],
  ["fav", "我的收藏", "star"],
  ["warn", "待核对", "warn"],
];
const mobile = matchMedia("(max-width:680px)");
function searchHint() {
  $("q").placeholder = mobile.matches
    ? t("搜索资源")
    : t("搜索资源、编号、模型或文件名");
}
mobile.addEventListener("change", searchHint);
searchHint();
const token = document.querySelector("meta[name=token]").content;
let data = [],
  result = [],
  db,
  view = localStorage.getItem("vrcView") || "grid",
  region = "all",
  limit = 48,
  selected = null,
  editId = null,
  tm;
const filters = ["cat", "model", "fmt", "src"];
async function api(path, payload) {
  const response = await fetch(
    path,
    payload
      ? {
          method: "POST",
          body: JSON.stringify(payload),
          headers: { "Content-Type": "application/json", "X-Library": token },
        }
      : {},
  );
  const obj = await response.json();
  if (!response.ok)
    throw new Error(message(obj.error) || t("连接已失效，请重新加载页面。"));
  return obj;
}
function show(msg) {
  clearTimeout(tm);
  const el = $("toast");
  (document.querySelector("dialog[open]") || document.body).append(el);
  el.textContent = msg;
  el.hidden = false;
  tm = setTimeout(() => (el.hidden = true), 3000);
}
function fail(ex) {
  show(
    ex.message === "Failed to fetch"
      ? t("无法连接本地服务。请重新运行 Start.cmd。")
      : ex.message,
  );
}
const titleOf = (v) => t(regions.find((r) => r[0] === v)[1]);
function inRegion(r, s) {
  return (
    s === "all" ||
    r.zone === s ||
    (s === "fav" && r.fav) ||
    (s === "warn" && r.issue)
  );
}
function options(id, label, opts) {
  const sel = $(id),
    old = sel.value;
  sel.replaceChildren(
    ...(label ? [new Option(t(label), "")] : []),
    ...opts.map((o) =>
      Array.isArray(o) ? new Option(o[1], o[0]) : new Option(t(o), o),
    ),
  );
  if ([...sel.options].some((o) => o.value === old)) sel.value = old;
}
function renderNav() {
  $("nav").innerHTML = regions
    .map(
      ([key, text, symbol]) =>
        '<button class="nav' +
        (key === "fav" ? " split" : "") +
        '" data-region="' +
        key +
        '" aria-pressed="' +
        (region === key) +
        '">' +
        icon(symbol) +
        t(text) +
        "<small>" +
        data.filter((r) => inRegion(r, key)).length +
        "</small></button>",
    )
    .join("");
  $("pins").innerHTML = data
    .filter((r) => r.cat === "模型本体")
    .slice(0, 7)
    .map((r) => {
      const model = Object.keys(r.models)[0] || r.name;
      return (
        '<button class="pin" data-model="' +
        esc(model) +
        '" aria-pressed="' +
        ($("model").value === model) +
        '">' +
        (r.cover
          ? '<img alt="" src="' + coverURL(r) + '" width="26" height="26">'
          : icon("person")) +
        esc(model) +
        "<small>" +
        data.filter((i) => model in i.models).length +
        "</small></button>"
      );
    })
    .join("");
}
async function load() {
  db = await api("/api/list");
  data = db.items;
  const rootLabel = document.querySelector("#root strong");
  rootLabel.textContent = db.root.split(/[\\/]/).pop();
  rootLabel.title = db.root;
  regions[3][0] = db.zones?.[2] || "自制";
  $("zone").options[2].value = regions[3][0];
  populate();
}
function populate() {
  const counts = new Map();
  data.forEach((r) => {
    const ms = Object.keys(r.models);
    ms.forEach((m) => counts.set(m, (counts.get(m) || 0) + 1));
    r.search = norm(
      [
        r.id,
        r.name,
        r.alias,
        r.folder,
        r.cat,
        t(r.cat),
        t(r.zone),
        ...r.formats.map((v) => t(v)),
        ...r.sources.map((v) => t(v)),
        r.notes,
        ...ms,
        r.keywords,
        ...r.formats,
      ].join("|"),
    );
  });
  const unique = (arr) =>
    [...new Set(arr)].sort((a, b) => t(a).localeCompare(t(b), language));
  options(
    "cat",
    "全部分类",
    db.categories.filter((c) => data.some((r) => r.cat === c)),
  );
  options("kind", "", db.categories);
  options("model", "适配模型", [
    ["?", t("未标注模型")],
    ...[...counts.keys()]
      .sort((a, b) => counts.get(b) - counts.get(a))
      .map((m) => [m, m + "  (" + counts.get(m) + ")"]),
  ]);
  options("fmt", "文件格式", unique(data.flatMap((r) => r.formats)));
  options("src", "资源来源", unique(data.flatMap((r) => r.sources)));
  $("warn").hidden = !db.warnings.length;
  $("warn").textContent = db.warnings.map(message).join("　");
  $("size").textContent =
    size(data.reduce((a, b) => a + b.size, 0)) +
    " · " +
    t("{n} 项", { n: data.length });
  renderNav();
  render(false);
}
function reset(regionName = "all", m = "") {
  region = regionName;
  filters.forEach((f) => ($(f).value = ""));
  $("q").value = "";
  $("model").value = m;
  if ($("drawer").open) $("drawer").close();
  renderNav();
  render();
}
function coverURL(r) {
  return "/cover/" + r.id + "?v=" + r.rev;
}
function art(r, j) {
  let label = r.sensitive ? t("限制预览") : t(r.formats[0] || r.zone);
  const sym =
    r.zone === "World"
      ? "globe"
      : r.cat === "服装"
        ? "shirt"
        : r.cat === "音频"
          ? "music"
          : r.zone === regions[3][0]
            ? "pen"
            : "box";
  return (
    '<div class="art">' +
    (r.cover
      ? '<img alt="" width="640" height="640" src="' +
        coverURL(r) +
        '" decoding="async" ' +
        (j > 8 ? 'loading="lazy"' : j === 0 ? 'fetchpriority="high"' : "") +
        ">"
      : '<div class="fallback c' +
        (r.id % 4) +
        '">' +
        icon(sym) +
        "<span>" +
        esc(label) +
        "</span></div>") +
    "</div>"
  );
}
function pills(r) {
  const ms = Object.keys(r.models);
  const model = $("model").value;
  if (ms.includes(model)) ms.unshift(...ms.splice(ms.indexOf(model), 1));
  if (!ms.length)
    return (
      '<span class="pill muted">' +
      esc(r.zone === "Avatar" ? t("未标注模型") : t(r.zone)) +
      "</span>"
    );
  const cut = matchMedia("(max-width:680px)").matches ? 1 : 2;
  return (
    ms
      .slice(0, cut)
      .map(
        (m) =>
          '<span class="pill" data-m="' +
          esc(m) +
          '" title="' +
          esc(m + " · " + t(r.models[m])) +
          '">' +
          esc(m) +
          (r.models[m] === "合集推测" ? " ?" : "") +
          "</span>",
      )
      .join("") +
    (ms.length > cut
      ? '<span class="pill count muted">+' + (ms.length - cut) + "</span>"
      : "")
  );
}
function card(r, j) {
  const n = esc(r.name),
    id = r.id;
  return (
    '<article class="card" data-id="' +
    id +
    '">' +
    art(r, j) +
    '<span class="code">#' +
    String(id).padStart(3, "0") +
    '</span><button class="star" data-act="fav" aria-pressed="' +
    r.fav +
    '" aria-label="' +
    t("收藏") +
    " " +
    n +
    '" title="' +
    t("收藏") +
    '">' +
    icon("star") +
    '</button><div class="body"><div class="caption"><h3><button class="jump" data-act="open" title="' +
    t("打开文件夹") +
    " · " +
    n +
    '" aria-label="' +
    t("打开文件夹") +
    " " +
    n +
    '">' +
    n +
    '</button></h3><i class="folder">' +
    icon("folder") +
    '</i></div><div class="meta">' +
    esc(t(r.cat)) +
    "<b></b>" +
    t("{n} 个文件", { n: r.count }) +
    "<b></b>" +
    size(r.size) +
    (r.issue
      ? '<span class="alert" title="' + esc(message(r.issue)) + '">!</span>'
      : "") +
    '</div><div class="bottom"><div class="pills">' +
    pills(r) +
    '</div><button class="details" data-act="detail" aria-label="' +
    t("详情") +
    " · " +
    n +
    '">' +
    t("详情") +
    icon("right") +
    "</button></div></div></article>"
  );
}
function draw() {
  $("items").classList.toggle("rows", view === "list");
  ["grid", "list"].forEach((id) =>
    $(id).setAttribute("aria-pressed", view === id),
  );
  $("items").innerHTML = result.slice(0, limit).map(card).join("");
  $("more").hidden = result.length <= limit;
  $("empty").hidden = result.length > 0;
  document.querySelector("#empty h2").textContent = t(
    data.length ? "没有找到资源" : "资源库为空",
  );
  document.querySelector("#empty p").textContent = t(
    data.length
      ? "试试其他名称，或减少筛选条件。"
      : "点击「录入资源」创建第一个文件夹。",
  );
  $("reset").textContent = t(data.length ? "查看全部资源" : "录入资源");
  $("page").textContent = result.length
    ? t("已展示 {shown} / {n} 项", {
        shown: Math.min(limit, result.length),
        n: result.length,
      })
    : "";
}
function render(top = true) {
  const [cat, model, fmt, src] = filters.map((f) => $(f).value);
  const q = $("q").value.trim().split(/\s+/).filter(Boolean).map(norm);
  if (
    q.length === 1 &&
    /^\d{1,3}$/.test(q[0]) &&
    data.some((r) => r.id === Number(q[0]))
  )
    q[0] = "#" + q[0];
  result = data.filter(
    (r) =>
      inRegion(r, region) &&
      (!cat || r.cat === cat) &&
      (!model ||
        (model === "?"
          ? !Object.keys(r.models).length
          : Object.hasOwn(r.models, model))) &&
      (!fmt || r.formats.includes(fmt)) &&
      (!src || r.sources.includes(src)) &&
      q.every((t) =>
        /^#\d+$/.test(t) ? r.id === Number(t.slice(1)) : r.search.includes(t),
      ),
  );
  result.sort(
    {
      id: (a, b) => a.id - b.id,
      desc: (a, b) => b.id - a.id,
      latest: (a, b) => b.date - a.date,
      name: (a, b) => a.name.localeCompare(b.name, language),
      size: (a, b) => b.size - a.size,
    }[$("sort").value],
  );
  filters.forEach((f) =>
    $(f).parentElement.classList.toggle("active", !!$(f).value),
  );
  $("title").textContent = titleOf(region);
  $("total").textContent = t("{n} 项", { n: result.length });
  $("clear").hidden = !q.length && !filters.some((f) => $(f).value);
  if (top) {
    limit = 48;
    window.scrollTo(0, 0);
  }
  draw();
}
function pathOf(r) {
  return db.root + "\\" + r.folder.replaceAll("/", "\\");
}
async function openItem(id, file) {
  await api("/api/open", { id, file });
  show(file ? t("已在资源管理器中定位文件") : t("已打开资源文件夹"));
}
async function detail(r) {
  selected = r;
  const files = await api("/filelist/" + r.id);
  if (selected !== r) return;
  const models = Object.entries(r.models);
  $("info").innerHTML =
    '<div class="line"><h2 id="detailName">#' +
    r.id +
    "　" +
    esc(r.name) +
    '</h2><button class="icon" data-close aria-label="' +
    t("关闭详情") +
    '" autofocus>' +
    icon("x") +
    '</button></div><div class="details-top">' +
    art(r, 0) +
    '<div class="summary"><strong>' +
    esc(t(r.zone) + " / " + t(r.cat)) +
    "</strong><p>" +
    esc(r.sources.map((x) => t(x)).join(" · ")) +
    "</p><p>" +
    t("{n} 个文件", { n: r.count }) +
    " · " +
    size(r.size) +
    (r.alias ? " · " + esc(r.alias) : "") +
    "</p><code>" +
    esc(pathOf(r)) +
    '</code><div class="buttons"><button id="go" class="primary">' +
    icon("folder") +
    t("打开文件夹") +
    '</button><button class="outline" id="edit">' +
    icon("pen") +
    t("编辑") +
    '</button><button class="icon" id="copy" title="' +
    t("复制路径") +
    '" aria-label="' +
    t("复制路径") +
    '">' +
    icon("copy") +
    "</button></div></div></div>" +
    (r.issue ? '<p class="notice">' + esc(message(r.issue)) + "</p>" : "") +
    (r.notes ? '<p class="notes">' + esc(r.notes) + "</p>" : "") +
    (models.length
      ? "<details " +
        (models.length <= 5 ? "open" : "") +
        "><summary>" +
        t("适配模型与依据") +
        " · " +
        models.length +
        '</summary><div class="fits">' +
        models
          .map(
            ([m, why]) =>
              "<span>" + esc(m) + "<small>" + esc(t(why)) + "</small></span>",
          )
          .join("") +
        "</div><small>" +
        t("依据现有命名与本地记录归纳，未逐一试穿。") +
        "</small></details>"
      : "") +
    '<div class="line files"><h3>' +
    t("文件定位") +
    '</h3><input type="search" id="findFile" aria-label="' +
    t("筛选文件") +
    '" placeholder="' +
    t("在目录中查找") +
    '"></div><div id="filelist"></div>';
  function drawFiles() {
    const s = norm($("findFile").value);
    $("filelist").innerHTML =
      files
        .map((f, i) =>
          !norm(f.path).includes(s)
            ? ""
            : '<button class="file" data-i="' +
              i +
              '" title="' +
              esc(f.old ? t("原路径") + " · " + f.old : t("在目录中定位")) +
              '">' +
              icon("file") +
              "<span>" +
              esc(f.path) +
              "</span><small>" +
              size(f.size) +
              "</small>" +
              icon("arrow") +
              "</button>",
        )
        .join("") || "<small>" + t("没有匹配的文件") + "</small>";
  }
  $("findFile").oninput = drawFiles;
  drawFiles();
  $("filelist").onclick = (e) => {
    const btn = e.target.closest("[data-i]");
    if (btn) openItem(r.id, files[btn.dataset.i].path).catch(fail);
  };
  $("copy").onclick = () =>
    navigator.clipboard
      .writeText(pathOf(r))
      .then(() => show(t("已复制路径")))
      .catch(fail);
  $("go").onclick = () => openItem(r.id).catch(fail);
  $("edit").onclick = () => {
    $("detail").close();
    editor(r);
  };
  $("detail").showModal();
}
function editor(r) {
  editId = r?.id ?? null;
  const f = $("entry").elements;
  $("editorTitle").textContent = r
    ? t("编辑资源") + " #" + r.id
    : t("录入资源");
  f.name.value = r?.name || "";
  f.zone.disabled = !!r;
  f.zone.value =
    r?.zone ||
    (["Avatar", "World", regions[3][0]].includes(region) ? region : "Avatar");
  f.cat.value =
    r?.cat ||
    $("cat").value ||
    { World: "场景互动", [regions[3][0]]: "Blender 工程", Avatar: "服装" }[
      f.zone.value
    ];
  f.models.value = r
    ? Object.keys(r.models).join(", ")
    : $("model").value.replace("?", "");
  f.notes.value = r?.notes || "";
  $("hint").textContent = r
    ? t("编辑只更新资源库信息，磁盘目录和文件保持原名。")
    : t("自动分配编号并打开新文件夹。把压缩包和预览图放进去后，点击顶部刷新。");
  $("fault").textContent = "";
  $("save").textContent = r ? t("保存修改") : t("创建并打开文件夹");
  $("editor").showModal();
}
$("zone").onchange = () => {
  $("kind").value = {
    World: "场景互动",
    [regions[3][0]]: "Blender 工程",
    Avatar: "服装",
  }[$("zone").value];
};
$("entry").onsubmit = async (e) => {
  e.preventDefault();
  $("save").disabled = true;
  try {
    const { id } = await api(editId ? "/api/edit" : "/api/add", {
      id: editId,
      ...Object.fromEntries(new FormData(e.target)),
    });
    $("editor").close();
    await load();
    if (editId) {
      show(t("已保存"));
      await detail(data.find((r) => r.id === id));
    } else {
      reset();
      $("q").value = "#" + id;
      render();
      await openItem(id);
    }
  } catch (err) {
    if ($("editor").open) $("fault").textContent = err.message;
    else fail(err);
  } finally {
    $("save").disabled = false;
  }
};
document.addEventListener("click", (e) => {
  const btn = e.target.closest("button");
  if (!btn) return;
  if (btn.hasAttribute("data-close")) btn.closest("dialog").close();
  if (btn.dataset.region) reset(btn.dataset.region);
  if (btn.dataset.model) reset("all", btn.dataset.model);
});
$("items").onclick = async (e) => {
  const btn = e.target.closest("[data-act]");
  if (!btn) return;
  const id = Number(btn.closest(".card").dataset.id);
  const r = data.find((i) => i.id === id);
  try {
    if (btn.dataset.act === "open") await openItem(id);
    if (btn.dataset.act === "detail") await detail(r);
    if (btn.dataset.act === "fav") {
      const res = await api("/api/favorite", { id, value: !r.fav });
      r.fav = res.fav;
      btn.setAttribute("aria-pressed", res.fav);
      renderNav();
      if (region === "fav") render(false);
    }
  } catch (ex) {
    fail(ex);
  }
};
$("more").onclick = () => {
  limit += 48;
  draw();
};
$("q").oninput = () => render();
filters.concat("sort").forEach(
  (k) =>
    ($(k).onchange = () => {
      renderNav();
      render();
    }),
);
matchMedia("(max-width:680px)").addEventListener("change", () => {
  if (data.length) draw();
});
$("clear").onclick = () => reset(region);
$("reset").onclick = () => (data.length ? reset() : editor());
$("root").onclick = () => api("/api/root", {}).catch(fail);
$("add").onclick = () => editor();
$("refresh").onclick = async () => {
  $("refresh").disabled = true;
  try {
    await api("/api/refresh", {});
    await load();
    show(t("已更新 {n} 项资源", { n: data.length }));
  } catch (e) {
    fail(e);
  } finally {
    $("refresh").disabled = false;
  }
};
for (const id of ["grid", "list"])
  $(id).onclick = () => {
    view = id;
    localStorage.setItem("vrcView", id);
    draw();
  };
$("menu").onclick = () => {
  $("drawer").append($("side"));
  $("drawer").showModal();
};
$("drawer").onclose = () => document.body.insertBefore($("side"), $("app"));
document.addEventListener("keydown", (e) => {
  if (
    (e.ctrlKey || e.metaKey) &&
    e.key.toLowerCase() === "k" &&
    !document.querySelector("dialog[open]")
  ) {
    e.preventDefault();
    $("q").focus();
    $("q").select();
  }
});
$("language").onchange = () => {
  translatePage($("language").value);
  localStorage.setItem("vrcLanguage", language);
  searchHint();
  if (db) populate();
  else load().catch(fail);
};
setInterval(() => fetch("/health").catch(() => {}), 180000);
load().catch((ex) => {
  $("warn").hidden = false;
  $("warn").textContent = t("资源库暂不可用，请重新启动。") + ex.message;
});

"use strict";
// Chinese keys are also the persisted labels in older local catalogs.
// Columns follow the English, Japanese and Korean locale order below.
const translations = {
  "VRC 资源管理器": ["VRC Resources Manager","VRC リソース管理","VRC 리소스 관리"],
  "跳至资源列表": ["Skip to assets","一覧へ移動","리소스 목록으로 건너뛰기"],
  "资源分区": ["Library sections","ライブラリの区分","라이브러리 구역"],
  "常用模型": ["Frequent avatars","よく使うアバター","자주 쓰는 아바타"],
  "打开资源根目录": ["Open library folder","ライブラリのフォルダーを開く","라이브러리 폴더 열기"],
  "打开导航": ["Open navigation","ナビゲーションを開く","탐색 메뉴 열기"],
  "搜索资源": ["Search assets","素材を検索","리소스 검색"],
  "搜索资源、编号、模型或文件名": ["Search by name, ID, avatar or file","名前、番号、アバター、ファイル名で検索","이름, 번호, 아바타, 파일명으로 검색"],
  "重新扫描文件": ["Rescan files","ファイルを再スキャン","파일 다시 검색"],
  "刷新资源库": ["Refresh library","ライブラリを更新","라이브러리 새로고침"],
  "录入资源": ["Add asset","素材を追加","리소스 추가"],
  "全部资源": ["All assets","すべての素材","전체 리소스"],
  "资源排序": ["Sort assets","並び替え","정렬 기준"],
  "编号升序": ["ID ↑","番号の昇順","번호 오름차순"],
  "编号降序": ["ID ↓","番号の降順","번호 내림차순"],
  "最近修改": ["Last modified","更新が新しい順","최근 수정순"],
  "名称顺序": ["Name","名前順","이름순"],
  "体积优先": ["Largest first","サイズが大きい順","큰 파일순"],
  "视图": ["View","表示方法","보기"],
  "网格视图": ["Grid view","グリッド表示","격자 보기"],
  "列表视图": ["List view","リスト表示","목록 보기"],
  "分类": ["Category","カテゴリー","분류"],
  "适配模型": ["Avatar fit","対応アバター","지원 아바타"],
  "文件格式": ["File type","ファイル形式","파일 형식"],
  "资源来源": ["Source","入手元","출처"],
  "重置筛选": ["Clear filters","絞り込みを解除","필터 초기화"],
  "资源列表": ["Assets","素材一覧","리소스 목록"],
  "没有找到资源": ["No matching assets","該当する素材がありません","일치하는 리소스가 없습니다"],
  "试试其他名称，或减少筛选条件。": ["Try another search or remove a filter.","検索語や絞り込み条件を変えてみてください。","다른 이름으로 검색하거나 필터를 줄여 보세요."],
  "查看全部资源": ["Show all assets","すべての素材を表示","전체 리소스 보기"],
  "加载更多": ["Load more","さらに表示","더 보기"],
  "分区与常用模型": ["Sections and avatars","区分とよく使うアバター","구역 및 자주 쓰는 아바타"],
  "关闭导航": ["Close navigation","ナビゲーションを閉じる","탐색 메뉴 닫기"],
  "关闭": ["Close","閉じる","닫기"],
  "资源名称": ["Asset name","素材名","리소스 이름"],
  "例如 星光外套": ["e.g. Starlight Coat","例 星明かりのコート","예시 별빛 코트"],
  "分区": ["Section","区分","구역"],
  "自制": ["Originals","自作","자작"],
  "Avatar": ["Avatar","アバター","아바타"],
  "World": ["World","ワールド","월드"],
  "用逗号分隔，如 Chiffon, Lime": ["Separate with commas, e.g. Chiffon, Lime","カンマ区切りで入力（例 Chiffon, Lime）","쉼표로 구분하세요 (예시 Chiffon, Lime)"],
  "备注": ["Notes","メモ","메모"],
  "导入顺序、来源、版本等": ["Import order, source, version…","導入順、入手元、バージョンなど","임포트 순서, 출처, 버전 등"],
  "取消": ["Cancel","キャンセル","취소"],
  "创建并打开文件夹": ["Create and open folder","作成してフォルダーを開く","폴더 만들고 열기"],
  "我的收藏": ["Favorites","お気に入り","즐겨찾기"],
  "待核对": ["Needs review","要確認","확인 필요"],
  "全部分类": ["All categories","全カテゴリー","모든 분류"],
  "未标注模型": ["Unspecified","未指定","미지정"],
  "限制预览": ["Preview hidden","プレビュー非表示","미리보기 숨김"],
  "收藏": ["Favorite","お気に入り","즐겨찾기"],
  "打开文件夹": ["Open folder","フォルダーを開く","폴더 열기"],
  "详情": ["Details","詳細","상세"],
  "关闭详情": ["Close details","詳細を閉じる","상세 정보 닫기"],
  "编辑": ["Edit","編集","편집"],
  "复制路径": ["Copy path","パスをコピー","경로 복사"],
  "适配模型与依据": ["Avatar compatibility and source","対応アバターと判断根拠","지원 아바타 및 판단 근거"],
  "依据现有命名与本地记录归纳，未逐一试穿。": ["Inferred from names and local records. Fit has not been tested.","名称やローカルの記録に基づく情報です。着用確認は行っていません。","파일 이름과 로컬 기록을 바탕으로 추정한 정보입니다. 실제 착용 여부는 확인하지 않았습니다."],
  "文件定位": ["Files","ファイル","파일"],
  "筛选文件": ["Filter files","ファイルを絞り込む","파일 필터"],
  "在目录中查找": ["Find in folder","フォルダー内を検索","폴더에서 찾기"],
  "原路径": ["Original path","元のパス","원래 경로"],
  "在目录中定位": ["Show in Explorer","エクスプローラーで表示","탐색기에서 보기"],
  "没有匹配的文件": ["No matching files","該当するファイルがありません","일치하는 파일이 없습니다"],
  "已复制路径": ["Path copied","パスをコピーしました","경로를 복사했습니다"],
  "已在资源管理器中定位文件": ["File selected in Explorer","エクスプローラーでファイルを選択しました","탐색기에서 파일을 선택했습니다"],
  "已打开资源文件夹": ["Asset folder opened","素材フォルダーを開きました","리소스 폴더를 열었습니다"],
  "编辑资源": ["Edit asset","素材を編集","리소스 편집"],
  "编辑只更新资源库信息，磁盘目录和文件保持原名。": ["Edits update the catalog. Folder and file names stay the same.","編集は管理情報にのみ反映され、ファイル名やフォルダー名は変わりません。","라이브러리 정보만 수정합니다. 폴더와 파일 이름은 그대로 유지됩니다."],
  "自动分配编号并打开新文件夹。把压缩包和预览图放进去后，点击顶部刷新。": ["A new numbered folder will open. Add your packages and cover, then click Refresh.","番号付きのフォルダーが開きます。パッケージと表紙画像を入れて、上部の更新ボタンを押してください。","번호가 붙은 새 폴더가 열립니다. 패키지와 미리보기를 넣고 상단의 새로고침을 누르세요."],
  "保存修改": ["Save changes","変更を保存","변경 사항 저장"],
  "已保存": ["Saved","保存しました","저장했습니다"],
  "语言": ["Language","言語","언어"],
  "资源库为空": ["Your library is empty","ライブラリは空です","라이브러리가 비어 있습니다"],
  "点击「录入资源」创建第一个文件夹。": ["Use Add asset to create your first folder.","「素材を追加」で最初のフォルダーを作成しましょう。","리소스 추가를 눌러 첫 폴더를 만드세요."],
  "{n} 项": ["{n} assets","{n} 件","{n}개"],
  "{n} 个文件": ["{n} files","{n} ファイル","파일 {n}개"],
  "已展示 {shown} / {n} 项": ["Showing {shown} of {n}","{n} 件中 {shown} 件を表示","{n}개 중 {shown}개 표시"],
  "已更新 {n} 项资源": ["Refreshed {n} assets","{n} 件の素材を更新しました","리소스 {n}개를 새로 고쳤습니다"],
  "模型本体": ["Base avatar","アバター本体","아바타 본체"],
  "服装": ["Clothing","衣装","의상"],
  "配饰": ["Accessories","アクセサリー","액세서리"],
  "发型": ["Hair","髪型","헤어"],
  "妆容与贴图": ["Makeup & textures","メイク・テクスチャ","메이크업 및 텍스처"],
  "鞋袜": ["Shoes & socks","靴・靴下","신발 및 양말"],
  "身体与预制件": ["Bodies & prefabs","素体・プレハブ","바디 및 프리팹"],
  "动作与表情": ["Motion & expressions","モーション・表情","모션 및 표정"],
  "道具": ["Props","小物","소품"],
  "插件与工具": ["Plugins & tools","プラグイン・ツール","플러그인 및 도구"],
  "场景互动": ["World interactions","ワールドギミック","월드 상호작용"],
  "Blender 工程": ["Blender projects","Blender プロジェクト","Blender 프로젝트"],
  "Unity 工程": ["Unity projects","Unity プロジェクト","Unity 프로젝트"],
  "音频": ["Audio","音声","오디오"],
  "参考图": ["References","参考画像","참고 이미지"],
  "合集与资料": ["Collections & docs","セット・資料","모음 및 자료"],
  "其他": ["Other","その他","기타"],
  "图片": ["Image","画像","이미지"],
  "分卷": ["Split archive","分割ファイル","분할 압축"],
  "手动录入": ["Manual entry","手動登録","직접 등록"],
  "自动入库": ["Agent import","自動登録","자동 등록"],
  "手动标注": ["Manual tag","手動設定","직접 지정"],
  "新增文件名": ["New file name","追加ファイル名","추가된 파일 이름"],
  "文件名": ["File name","ファイル名","파일 이름"],
  "资源名": ["Asset name","素材名","리소스 이름"],
  "合集推测": ["Inferred from collection","セットから推定","모음에서 추정"],
  "入库核对 · 名称与包内路径": ["Name and package paths","商品名とパッケージ内のパス","이름 및 패키지 내부 경로"],
  "未按编号建档": ["Unnumbered item","番号未設定","번호 없음"],
  "缺少原目录": ["Original folder missing","元のフォルダーがありません","원래 폴더 없음"],
  "缺少入库目录": ["Imported folder missing","登録先フォルダーがありません","등록 폴더 없음"],
  "空目录，等待放入文件。": ["This folder is empty. Add your files.","フォルダーは空です。ファイルを追加してください。","폴더가 비어 있습니다. 파일을 추가하세요."],
  "{n} 个原文件已更名或移出。": ["{n} original files renamed or moved.","元のファイル {n} 件が移動または改名されました。","원본 파일 {n}개의 이름이나 위치가 바뀌었습니다."],
  "路径不可用，请刷新资源库。": ["Path unavailable. Refresh the library.","パスが無効です。ライブラリを更新してください。","경로를 사용할 수 없습니다. 새로고침하세요."],
  "资源库正在写入，请稍后重试。": ["Library busy. Try again shortly.","書き込み中です。しばらくしてからお試しください。","라이브러리 저장 중입니다. 잠시 후 다시 시도하세요."],
  "找不到该资源，请刷新。": ["Asset missing. Refresh the library.","素材が見つかりません。更新してください。","리소스가 없습니다. 새로고침하세요."],
  "文件未收录。": ["File not indexed.","未登録のファイルです。","등록되지 않은 파일입니다."],
  "文件已移出。": ["File moved.","ファイルは移動されました。","파일이 이동되었습니다."],
  "不支持的操作。": ["Unsupported operation.","この操作には対応していません。","지원하지 않는 작업입니다."],
  "名称为空、过长或含有 Windows 不允许的字符。": ["Enter a valid Windows name of up to 75 characters.","Windows で有効な名前を75文字以内で入力してください。","Windows에서 사용할 수 있는 이름을 75자 이내로 입력하세요."],
  "请检查分类和备注。": ["Check the category and notes.","カテゴリーとメモを確認してください。","분류와 메모를 확인하세요."],
  "适配模型名称过长。": ["Check the number and length of avatar names.","アバター名の数と長さを確認してください。","아바타 이름의 개수와 길이를 확인하세요."],
  "请选择分区。": ["Choose a section.","区分を選択してください。","구역을 선택하세요."],
  "请求大小有误。": ["Invalid request size.","リクエストのサイズが無効です。","요청 크기가 잘못되었습니다."],
  "操作失败，请检查目录和运行日志。": ["Check the folder and manager.log.","フォルダーと manager.log を確認してください。","폴더와 manager.log를 확인하세요."],
  "连接已失效，请重新加载页面。": ["Session expired. Reload the page.","接続が切れました。ページを再読み込みしてください。","연결이 만료되었습니다. 페이지를 다시 불러오세요."],
  "无法连接本地服务。请重新运行 Start.cmd。": ["Cannot connect. Run Start.cmd again.","接続できません。Start.cmd を再実行してください。","연결할 수 없습니다. Start.cmd를 다시 실행하세요."],
  "资源库暂不可用，请重新启动。": ["Library unavailable. Restart the app.","ライブラリを利用できません。再起動してください。","라이브러리를 사용할 수 없습니다. 다시 시작하세요."],
  "找不到分区": ["Section not found","区分が見つかりません","구역을 찾을 수 없습니다"],
  "发现重复编号 #{n}，请先更正文件夹名称。": ["Duplicate ID #{n}. Rename one of the folders.","番号 #{n} が重複しています。フォルダー名を修正してください。","번호 #{n}이 중복됩니다. 폴더 이름을 수정하세요."],
};

const locales = ["zh-CN", "en", "ja", "ko"];
const initialLanguage = [localStorage.getItem("vrcLanguage"), ...navigator.languages]
  .map(code => locales.find(tag => tag.split("-")[0] === code?.split("-")[0]))
  .find(Boolean) || "en";
let language = initialLanguage;

function t(key, args = {}) {
  if (key === "Originals") key = "自制";
  let phrase = Object.hasOwn(translations, key)
    ? translations[key][locales.indexOf(language)-1] ?? key
    : key;
  if (language === "en" && args.n === 1) {
    phrase = phrase.replace(/\b(assets|files)\b/, word => word.slice(0,-1));
  }
  return phrase.replace(/\{(\w+)\}/g, (match, id) =>
    Object.hasOwn(args, id) ? args[id].toLocaleString(language) : match
  );
}

function message(s) {
  if (!s) return "";
  for (const key of ["未按编号建档", "缺少原目录", "缺少入库目录", "找不到分区"]) {
    if (s.startsWith(key + " ")) return t(key) + s.slice(key.length);
  }
  return t(s)
    .replace(/发现重复编号 #(\d+)，请先更正文件夹名称。/g, (_,n) => t("发现重复编号 #{n}，请先更正文件夹名称。", {n}))
    .replace(/(\d+) 个原文件已更名或移出。/g, (_,n) => t("{n} 个原文件已更名或移出。",{n:Number(n)}))
    .replace("空目录，等待放入文件。", t("空目录，等待放入文件。"));
}

// Keep references only to the static template. Never rewrite file names,
// notes, custom model tags, or text entered by a user.
const applyText = [];
const walker = document.createTreeWalker(document, NodeFilter.SHOW_TEXT);
while (walker.nextNode()) {
  const node = walker.currentNode;
  const key = node.nodeValue.trim();
  if (Object.hasOwn(translations,key)) applyText.push(()=>{ node.nodeValue = t(key); });
}
for (const el of document.querySelectorAll("[title],[placeholder],[aria-label]")) {
  for (const attr of ["title", "placeholder", "aria-label"]) {
    const key = el.getAttribute(attr);
    if (key && Object.hasOwn(translations,key)) applyText.push(()=>el.setAttribute(attr,t(key)));
  }
}
function translatePage(code) {
  language = code;
  document.documentElement.lang = code;
  document.getElementById("language").value = code;
  for (const fn of applyText) fn();
}
translatePage(initialLanguage);

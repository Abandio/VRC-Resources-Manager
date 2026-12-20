# VRC-Resources-Manager

[English](./README.md) · **简体中文** · [日本語](./README.ja.md) · [한국어](./README.ko.md)

想给某个 Avatar 换衣服时，直接按适配模型筛选，点卡片就能打开资源文件夹。同一商品的不同版本和适配包可以放在一起，World 素材和自制工程各有分区。所有资源都留在本机的普通文件夹里。

[下载 ZIP](https://github.com/Abandio/VRC-Resources-Manager/archive/refs/heads/main.zip) · [自动入库技能](./.agents/skills/vrc-resource-import/SKILL.md) · [MIT 许可证](./LICENSE)

![示例资源库中的服装、场景与 Blender 工程](./docs/zh-CN.png)

*截图使用虚构条目和原创插画，下载包只包含管理器。*

## 在 Windows 上开始使用

1. 安装 [Python 3.12 或更新版本](https://www.python.org/downloads/windows/)，保留 Python 启动器或将 Python 加入 PATH。将 ZIP 完整解压到有写入权限的文件夹。
2. 首次双击 **Setup.cmd**。它会创建独立的 `.venv` 环境并联网安装 Pillow 和 Requests。使用入库技能时请保留隐藏的 `.agents` 目录。
3. 双击 **Start.cmd** 并保持窗口开启。浏览器未自动打开时访问[本地资源库](http://127.0.0.1:17861/)。右上角地球图标可切换语言，浏览器会记住选择。
4. 点 **录入资源**，填写名称、分区和分类。服装可填写 `Chiffon, Lime` 等适配模型。把压缩包和可选的 `cover.jpg` 放进自动创建的目录，回到页面点 **刷新**。

安装后日常浏览可离线使用，无需 Unity、账号或 AI 代理。

## 快速查找

按 **Ctrl K** 开始搜索。输入 `#1` 精确定位编号，也可搜索名称、原文件名、备注或模型别名。将「适配模型」和分类、格式、来源组合筛选。单击卡片打开文件夹，点「详情」查看适配依据并在资源管理器中选中文件。编辑显示名不会重命名磁盘上的文件。

## 目录约定

```text
Library/
  Avatar/1 Cloud Knit/
    Cloud_Knit_Chiffon.zip
    Cloud_Knit_Lime.zip
    cover.jpg
  World/2 Pine Retreat/
    Pine_Retreat.unitypackage
  Originals/3 Prism Study/
    prism.blend
    Textures/
```

三个分区共用一套编号。压缩包放在编号目录首层，自制工程保留贴图等相对路径。已有编号目录可直接刷新识别。首次使用前，若想放到其他盘，将 [config.example.json](./config.example.json) 复制成 `config.json`，把 `root` 改成专用目录的绝对路径，例如 `E:/VRLibrary`。端口冲突时修改 `port`，重启后生效。请为每个独立资源库保留对应的 `data/`。

## 可选的批量入库

把新资源放进 `Inbox/`，让能访问本机目录的代理读取 [AGENTS.md](./AGENTS.md) 和 [入库技能](./.agents/skills/vrc-resource-import/SKILL.md)。可以直接这样说。

> 请整理 Inbox，合并同一资源的不同版本和适配包，核对预览图，将确认的资源加入库中，并列出未处理的项目。

也可以在项目目录打开 PowerShell，先扫描和核对。

```powershell
$cli = '.\.agents\skills\vrc-resource-import\scripts\vrc_import.py'
& .\.venv\Scripts\python.exe $cli scan
& .\.venv\Scripts\python.exe $cli verify
```

代理会先核对方案并预演。Inbox 和库内散放的普通资源默认**移动**，外部来源和有依赖的工程默认复制。操作前请备份。适配依据来自文件名和包内路径，存疑时需复核。可安装 [7-Zip](https://www.7-zip.org/) 读取 7z 和 RAR 目录。

预览图依次采用核实后的 BOOTH 商品主图、包内展示图、真实 Blender 或 Prefab 截图。找不到合适图片就留空。查 BOOTH 需要联网，也可以要求代理仅用本地文件。代理按需运行，不会在后台持续监视目录。

## 维护与隐私

- 备份资源目录、`data/` 和 `config.json`。如需撤回批次，保留外部原件及 `work/import-previews/`。仅靠索引无法还原丢失的资源。
- 服务仅监听 `127.0.0.1`，连续 30 分钟没有请求会退出。再次双击 **Start.cmd** 即可重连。启动失败时查看 `manager.log`。
- 请勿将付费资源、封面、导入方案或本地日志提交到公开仓库或问题区。每份素材仍适用原作者许可。本项目独立开发，与 VRChat 和 BOOTH 无隶属关系。
- 安装后可运行 `.\.venv\Scripts\python.exe -m unittest discover -s tests -v` 执行离线测试。界面翻译位于 [web/i18n.js](./web/i18n.js)。

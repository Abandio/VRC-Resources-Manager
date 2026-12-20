# VRC-Resources-Manager

**English** · [简体中文](./README.zh-CN.md) · [日本語](./README.ja.md) · [한국어](./README.ko.md)

Find the right outfit for an avatar, keep different builds of the same asset together, and jump straight to a file in Windows Explorer. VRC-Resources-Manager runs on your PC and catalogs ordinary folders.

[Download ZIP](https://github.com/Abandio/VRC-Resources-Manager/archive/refs/heads/main.zip) · [Agent skill](./.agents/skills/vrc-resource-import/SKILL.md) · [MIT license](./LICENSE)

![Example library with clothing, worlds and Blender projects](./docs/en.png)

*The screenshot uses fictional entries and original illustrations. Downloads contain the manager only.*

## Get started on Windows

1. Install [Python 3.12 or newer](https://www.python.org/downloads/windows/) with the Python launcher or add Python to PATH. Extract the entire ZIP to a writable folder.
2. Run **Setup.cmd** once. It creates a local `.venv` and downloads Pillow and Requests. Keep the hidden `.agents` folder if you plan to use the import skill.
3. Run **Start.cmd**. Keep its window open and visit [the local library](http://127.0.0.1:17861/) if your browser does not open. Pick a language using the globe. Your browser remembers your choice.
4. Select **Add asset**, choose a section and category, and enter a name. For clothing, enter supported avatars such as `Chiffon, Lime`. Place packages and an optional `cover.jpg` in the new folder, then click **Refresh**.

The catalog works offline after setup. No Unity installation, account or agent is required for everyday browsing.

## Find an asset

Press **Ctrl K**, enter `#1` for an exact ID or search across names, file names, notes and avatar aliases. Combine **Avatar fit** with category, file type and source. Click a card to open its folder. **Details** shows compatibility evidence and selects individual files in Explorer. Search and display names can change without renaming the original files.

## Folder layout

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

Use one unique number per asset across all sections. Keep project dependencies in their relative folders. Refresh picks up existing numbered folders. To choose another dedicated library before first use, copy [config.example.json](./config.example.json) to `config.json` and set `root` to an absolute path such as `E:/VRLibrary`. The `port` setting lets you avoid a conflict. Restart after changes. Keep each library paired with its own `data/` folder.

## Optional batch import

Put new downloads in `Inbox/`. Ask a local coding agent with access to this folder to read [AGENTS.md](./AGENTS.md) and follow the [import skill](./.agents/skills/vrc-resource-import/SKILL.md). For example,

> Organize Inbox, group versions and avatar variants, check previews, import the verified items and report anything uncertain.

You can also start with a scan in PowerShell from the project folder.

```powershell
$cli = '.\.agents\skills\vrc-resource-import\scripts\vrc_import.py'
& .\.venv\Scripts\python.exe $cli scan
& .\.venv\Scripts\python.exe $cli verify
```

The agent reviews the plan before applying it. Ordinary packages in Inbox and loose files in the library **move** by default. External sources and projects with dependencies are copied. Back up first. Compatibility is inferred from names and archive paths, so check unusual matches. Install [7-Zip](https://www.7-zip.org/) for optional 7z and RAR inspection.

Cover lookup starts with a verified BOOTH page, then package images, then a genuine Blender or Prefab screenshot if available. The agent leaves unresolved covers blank. BOOTH lookup uses the network. You can request local-only import. The app does not watch Inbox in the background.

## Maintenance and privacy

- Back up the resource folder, `data/` and `config.json`. Keep original copies and `work/import-previews/` for batch rollback. Catalog metadata cannot restore deleted assets.
- The service listens on `127.0.0.1` and exits after 30 idle minutes. Run **Start.cmd** again to reconnect. Check `manager.log` if startup fails.
- Keep paid assets, covers, import plans and local logs out of public issues and commits. Each asset retains its own license. This independent project is unaffiliated with VRChat or BOOTH.
- To run offline tests after setup, use `.\.venv\Scripts\python.exe -m unittest discover -s tests -v`. UI translations live in [web/i18n.js](./web/i18n.js).

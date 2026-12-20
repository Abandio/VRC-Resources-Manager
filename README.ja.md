# VRC-Resources-Manager

[English](./README.md) · [简体中文](./README.zh-CN.md) · **日本語** · [한국어](./README.ko.md)

着せたいアバターで衣装を絞り込み、カードをクリックしてエクスプローラーでフォルダーを開けます。同じ商品のバージョン違いやアバター別のファイルは一か所にまとめ、ワールド用の素材や自作プロジェクトは別の区分で管理できます。

[ZIP をダウンロード](https://github.com/Abandio/VRC-Resources-Manager/archive/refs/heads/main.zip) · [一括登録スキル](./.agents/skills/vrc-resource-import/SKILL.md) · [MIT ライセンス](./LICENSE)

![衣装、ワールド素材、Blender プロジェクトの表示例](./docs/ja.png)

*画面のサンプルには架空の登録情報とオリジナルのイラストを使っています。配布物に素材は含まれません。*

## Windows でのセットアップ

1. [Python 3.12 以降](https://www.python.org/downloads/windows/) をインストールします。Python ランチャーを有効にするか、Python を PATH に追加してください。書き込み可能なフォルダーに ZIP をすべて展開します。
2. 初回は **Setup.cmd** を実行します。専用の `.venv` が作成され、Pillow と Requests がダウンロードされます。一括登録を使う場合は、隠しフォルダー `.agents` も残してください。
3. **Start.cmd** を実行し、ウィンドウを開いたままにします。ブラウザーが開かない場合は[ローカルライブラリ](http://127.0.0.1:17861/)にアクセスしてください。右上の地球アイコンで選んだ言語はブラウザーに保存されます。
4. **素材を追加** で素材名、区分、カテゴリーを指定します。衣装の場合は対応アバターを `Chiffon, Lime` のように入力します。開いたフォルダーにパッケージと必要に応じて `cover.jpg` を入れ、画面上部の更新ボタンを押します。

セットアップ後はオフラインで閲覧できます。通常の利用に Unity、アカウント、AI エージェントは不要です。

## 素材を探す

**Ctrl K** で検索欄に移動します。`#1` で番号を指定でき、素材名、ファイル名、メモ、アバターの別名でも検索できます。「対応アバター」とカテゴリー、ファイル形式、入手元を組み合わせて絞り込めます。「詳細」では対応の根拠を確認し、ファイルをエクスプローラーで選択できます。表示名を編集しても実際のファイル名は変わりません。

## フォルダー構成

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

番号は全区分で重複しないようにします。圧縮ファイルは番号付きフォルダーの直下に置き、プロジェクト内の相対パスは維持してください。既存の番号付きフォルダーは更新時に検出されます。

保存先を変える場合は初回起動前に [config.example.json](./config.example.json) を `config.json` にコピーし、`root` に専用フォルダーの絶対パス（例 `E:/VRLibrary`）を指定します。ポートが競合する場合は `port` を変更し、再起動してください。ライブラリごとに対応する `data/` を保管します。

## エージェントによる一括登録（任意）

素材を `Inbox/` に置き、このフォルダーにアクセスできるエージェントに [AGENTS.md](./AGENTS.md) と [登録スキル](./.agents/skills/vrc-resource-import/SKILL.md) を読ませます。次のように依頼できます。

> Inbox を整理し、同じ商品のバージョン違いやアバター別のファイルをまとめてください。プレビューを確認してから登録し、判断できなかったものを報告してください。

プロジェクトのフォルダーで PowerShell を開くと、登録前のスキャンと確認もできます。

```powershell
$cli = '.\.agents\skills\vrc-resource-import\scripts\vrc_import.py'
& .\.venv\Scripts\python.exe $cli scan
& .\.venv\Scripts\python.exe $cli verify
```

エージェントは登録計画を確認してから実行します。既定では Inbox とライブラリ内の未整理のパッケージを**移動**し、外部のファイルや依存関係のあるプロジェクトはコピーします。事前にバックアップしてください。対応アバターはファイル名やパッケージ内のパスから推定するため、曖昧な場合は確認が必要です。7z と RAR の一覧取得には [7-Zip](https://www.7-zip.org/) が使えます。

表紙は BOOTH の該当商品、同梱画像、Blender または Prefab の実際のスクリーンショットの順に確認し、適切な画像がなければ空欄にします。BOOTH の検索には通信が発生します。ローカルファイルだけでの作業も依頼できます。常駐監視は行いません。

## 保守とプライバシー

- 素材フォルダー、`data/`、`config.json` をバックアップしてください。一括登録を取り消すにはコピー元と `work/import-previews/` も保管します。管理情報だけでは削除した素材を復元できません。
- サーバーは `127.0.0.1` でのみ待ち受け、リクエストがない状態が 30 分続くと終了します。再接続には **Start.cmd** を実行します。起動に失敗した場合は `manager.log` を確認してください。
- 購入した素材、表紙、登録計画、ログを公開リポジトリや Issue に添付しないでください。素材には各作者の利用規約が適用されます。本プロジェクトは VRChat および BOOTH とは独立しています。
- セットアップ後、`.\.venv\Scripts\python.exe -m unittest discover -s tests -v` でオフラインテストを実行できます。画面の翻訳は [web/i18n.js](./web/i18n.js) にあります。

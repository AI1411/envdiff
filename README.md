# envdiff

複数の `.env` ファイルを比較し、環境ごとに不足しているキーや値の違いを調べます。設定値そのものをログに出さずに、デプロイ前の確認を行うためのツールです。

## インストール

Apple Silicon 搭載の macOS 15 以降に対応しています。ビルドには Xcode Command Line Tools が必要です。

```sh
brew install ai1411/tap/envdiff
brew test ai1411/tap/envdiff
```

Homebrew が Python 3.13 を管理し、Blood 0.0.26 はビルド時だけ使用します。

<details>
<summary>ソースから開発する場合</summary>

Blood 0.0.26 と Python 3.13 を用意し、リポジトリ直下で実行します。

```sh
make check
```

</details>

## 拡張機能

`./envdiff validate .env --schema types.json` は `{"PORT":"integer","DEBUG":"boolean","API":"url"}` のような JSON を読み込みます。違反時はキーと期待型だけを出力して終了 1、スキーマ不正は終了 2 です。

## ローカル環境と本番環境を比較する

```sh
envdiff .env.local .env.production
```

```text
KEY             LOCAL    PRODUCTION   RESULT
DATABASE_URL    set      set          different
REDIS_URL       set      missing      local only
LOG_LEVEL       set      set          same
PAYMENT_KEY     empty    set          empty in local
```

`missing` はキーの定義がない状態、`empty` は `PAYMENT_KEY=` のように値が空の状態を表します。環境によって接続先が変わる場合、`different` は想定どおりの結果です。

## 開発計画

- [x] コメントや引用符を含むファイルを読み取り、値を表示せずに比較する
- [x] `envdiff generate-example` でキーだけを含む `.env.example` を生成する
- [x] `envdiff check` で必須キーの欠落を検出し、CI で判定できる終了コードを返す
- [x] URL、数値、真偽値などの形式を検証する

## 結果を共有する前に

キー名だけでも利用中のサービスや構成が分かる場合があります。公開するログや Issue には必要な行だけを載せてください。

## 設計と実装タスク

[要件定義](docs/requirements.md) · [詳細設計](docs/design.md) · [Issue 一覧](https://github.com/AI1411/envdiff/issues)

P0 は初版、P1 は追加機能です。

<a name="tasks"></a>

| 優先度 | 要件 | タスク | 先行要件 |
| --- | --- | --- | --- |
| P0 | [R01](docs/requirements.md#r01) | [#1 値を実行せずに dotenv 形式を解析する](https://github.com/AI1411/envdiff/issues/1) | なし |
| P0 | [R02](docs/requirements.md#r02) | [#2 キーの状態と差分を安全な表で出力する](https://github.com/AI1411/envdiff/issues/2) | R01 |
| P0 | [R03](docs/requirements.md#r03) | [#3 キーだけの .env.example を生成する](https://github.com/AI1411/envdiff/issues/3) | R01 |
| P0 | [R04](docs/requirements.md#r04) | [#4 check で CI の必須キー検証を実装する](https://github.com/AI1411/envdiff/issues/4) | R01、R02 |
| P1 | [R05](docs/requirements.md#r05) | [#5 スキーマに基づく型検証を追加する](https://github.com/AI1411/envdiff/issues/5) | R04 |

## 操作例

### 左右の列に比較元のファイル名を表示する

```sh
envdiff .env.local .env.production
```

比較の先頭に左右のファイル名を指定順で表示し、同じ名前の場合は区別できる親パスを添える。

### 一致したキーを隠して差分だけを表示する

```sh
envdiff .env.local .env.production --diff-only
```

片側のみ・空値との差・値の相違を残し、同一のキーを省く。

### check の結果を欠落と空値に分けて集計する

```sh
envdiff check .env --example .env.example
```

必須キー総数・設定済み・欠落・空値の件数を表示し、修正対象を状態別に列挙する。

### 構文エラーにファイル名と修正のヒントを付ける

```sh
envdiff .env.local .env.production
```

エラーのあるファイル名、行番号、重複キー・引用符未閉鎖などの理由を表示する。

### 設定例を保存前にプレビューする

```sh
envdiff generate-example .env --dry-run
```

保存時と同じ順序でキーと等号だけを標準出力に表示する。

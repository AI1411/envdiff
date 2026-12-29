# envdiff

複数の `.env` ファイルを比較し、環境ごとに不足しているキーや値の違いを調べます。設定値そのものをログに出さずに、デプロイ前の確認を行うためのツールです。

> **開発状況**　[Blood](https://github.com/anomalyco/blood) で実装予定の CLI です。現在は設計段階で、以下のコマンドと出力は完成時のイメージです。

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

- [ ] コメントや引用符を含むファイルを読み取り、値を表示せずに比較する
- [ ] `envdiff generate-example` でキーだけを含む `.env.example` を生成する
- [ ] `envdiff check` で必須キーの欠落を検出し、CI で判定できる終了コードを返す
- [ ] URL、数値、真偽値などの形式を検証する

## 結果を共有する前に

キー名だけでも利用中のサービスや構成が分かる場合があります。公開するログや Issue には必要な行だけを載せてください。

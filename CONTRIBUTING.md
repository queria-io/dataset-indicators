# ビルドと更新

データセットの概要は [README.md](README.md) にあります。ここにはこのリポジトリでデータセットをビルド・更新する手順を書きます。

```bash
git clone https://github.com/queria-io/dataset-shared.git shared  # 更新は git -C shared pull
uv sync
uv run python -c "import main; main.fetch()"
uv run dbt build --profiles-dir ci   # 公開しないビルド
scripts/build.sh                     # ビルドして Queria に公開する
```

指標や国を足すとき、定義の説明を直すときは、[queria-io/vocabulary](https://github.com/queria-io/vocabulary) の `indicators/` を変えます。次の更新でこのデータセットに入ります。国が増えたら、このリポジトリの README.md と `datapackage.json` の説明も直します。

# UE MorphTarget リターゲットツール

マッピングファイルに従ってカーブ名を変換し、カーブ駆動のフェイシャル AnimSequence を新しい Skeletal Mesh にリターゲットする Unreal Engine エディター Python スクリプト。

## 対応バージョン

- Unreal Engine 5.6
- Unreal Engine 5.7

## 必要条件

- **Editor Scripting Utilities** と **Python Editor Script Plugin** が有効なこと
- Morph Target をインポート済みの Skeletal Mesh がプロジェクトに存在すること

## マッピングファイルの形式

各行を空白文字で区切った 2 列形式。Morph Target 名にスペースを含めることができます。同じソースカーブ名を複数行に記述して複数の Morph Target を同時に駆動できます：

```
# ソースカーブ名        Morph Target 名
jawOpen               jawOpen
jawOpen               tongue_jawOpen
tongueOut             tongue_tongueOut
```

- `#` 行はコメント、空行は無視
- Morph Target 名が重複している場合は警告を出してスキップ
- 大文字・小文字を区別

`arkit_mapping.txt` には標準 ARKit BlendShape 全 52 種が参照テンプレートとして含まれています。

## 設定

`retarget_anim_to_mesh.py` を開き、先頭の設定セクションを編集してください：

```python
SOURCE_ANIM_PATH  = "/Game/Capture.Capture"
MAPPING_FILE_PATH = "C:/arkit_mapping.txt"
TARGET_MESH_PATH  = "/Game/MyHead.MyHead"
OUTPUT_PATH       = "/Game"
OUTPUT_NAME       = "Retargeted_FaceAnim"
```

## 使い方

**ツール > Python スクリプトを実行** → `retarget_anim_to_mesh.py` を選択

## 出力

`OUTPUT_PATH/OUTPUT_NAME` に新しい AnimSequence が生成されます。ソースカーブがマッピングに従って Morph Target 名に変換されます。1 つのソースカーブを複数の出力カーブに書き込むことができます。フレーム数と長さはソースアニメーションと同じです。

## トラブルシューティング

| メッセージ | 対処法 |
|---|---|
| `Morph target not found: X` | 名前の不一致（大文字・小文字区別）。ターゲットメッシュの Morph Target 一覧を確認してください。 |
| `No ARKit curve names found in source` | ソースアニメーションにマッピングファイルのカーブ名が存在しない。 |
| `Mapping file not found` | `MAPPING_FILE_PATH` は絶対パスで指定してください。 |

---

## ライセンス

MIT

# UE MorphTarget 重定向工具

通过映射文件重命名曲线，将曲线驱动的面部 AnimSequence 重定向到新 Skeletal Mesh 的 Unreal Engine 编辑器 Python 脚本。

## 支持版本

- Unreal Engine 5.6
- Unreal Engine 5.7

## 环境要求

- 需启用 **Editor Scripting Utilities** 和 **Python Editor Script Plugin**
- 项目中已导入带有 Morph Target 的 Skeletal Mesh

## 映射文件格式

每行两列，空白符分隔。Morph Target 名称可包含空格。同一源曲线名可出现多行以驱动多个 Morph Target：

```
# 源曲线名              Morph Target 名称
jawOpen               jawOpen
jawOpen               tongue_jawOpen
tongueOut             tongue_tongueOut
```

- `#` 开头为注释，空行忽略
- 重复的 Morph Target 名称跳过并输出警告
- 大小写敏感

附带的 `arkit_mapping.txt` 包含全部 52 个标准 ARKit BlendShape，可作为参考模板。

## 配置

打开 `retarget_anim_to_mesh.py`，编辑顶部的配置区：

```python
SOURCE_ANIM_PATH  = "/Game/Capture.Capture"
MAPPING_FILE_PATH = "C:/arkit_mapping.txt"
TARGET_MESH_PATH  = "/Game/MyHead.MyHead"
OUTPUT_PATH       = "/Game"
OUTPUT_NAME       = "Retargeted_FaceAnim"
```

## 使用方法

**工具 > 执行 Python 脚本** → 选择 `retarget_anim_to_mesh.py`

## 输出

在 `OUTPUT_PATH/OUTPUT_NAME` 生成新 AnimSequence，源曲线按映射重命名为 Morph Target 名称。一个源曲线可写入多个输出曲线。帧数和时长与源动画一致。

## 常见问题

| 提示信息 | 解决方法 |
|---|---|
| `Morph target not found: X` | 名称不匹配（大小写敏感），请核对目标网格体的 Morph Target 列表。 |
| `No ARKit curve names found in source` | 源动画中不存在映射文件中的曲线名称。 |
| `Mapping file not found` | `MAPPING_FILE_PATH` 请使用绝对路径。 |

---

## 许可证

MIT

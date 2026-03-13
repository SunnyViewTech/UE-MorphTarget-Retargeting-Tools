# UE MorphTarget Retargeting Tools

Unreal Engine Editor Python script for retargeting curve-driven facial AnimSequences to a new Skeletal Mesh by remapping curve names via a mapping file.

## Supported Versions

- Unreal Engine 5.6
- Unreal Engine 5.7

## Requirements

- **Editor Scripting Utilities** and **Python Editor Script Plugin** enabled
- A Skeletal Mesh with morph targets imported into the project

## Mapping File Format

Two whitespace-separated columns per line. Morph target names may contain spaces. The same source name can appear on multiple lines to drive multiple morph targets:

```
# Source Curve Name    Morph Target Name
jawOpen               jawOpen
jawOpen               tongue_jawOpen
tongueOut             tongue_tongueOut
```

- `#` lines are comments; blank lines are ignored
- Duplicate morph target names are skipped with a warning
- Case-sensitive matching

`arkit_mapping.txt` contains all 52 standard ARKit blendshapes as a reference.

## Configure

Open `retarget_anim_to_mesh.py` and edit the config section at the top:

```python
SOURCE_ANIM_PATH  = "/Game/Capture.Capture"
MAPPING_FILE_PATH = "C:/arkit_mapping.txt"
TARGET_MESH_PATH  = "/Game/MyHead.MyHead"
OUTPUT_PATH       = "/Game"
OUTPUT_NAME       = "Retargeted_FaceAnim"
```

## Usage

**Tools > Execute Python Script** → select `retarget_anim_to_mesh.py`

## Output

A new AnimSequence at `OUTPUT_PATH/OUTPUT_NAME` with source curves remapped to morph target names. One source curve can be written to multiple output curves. Frame count and length match the source animation.

## Troubleshooting

| Message | Fix |
|---|---|
| `Morph target not found: X` | Name mismatch (case-sensitive). Check spelling against the target mesh. |
| `No ARKit curve names found in source` | Source animation doesn't use the curve names in the mapping file. |
| `Mapping file not found` | Use an absolute path for `MAPPING_FILE_PATH`. |

---

## License

MIT

# -*- coding: utf-8 -*-
"""
Unreal Engine Python Script — retarget_anim_to_mesh
Retarget an ARKit curve-driven AnimSequence to a new SkeletalMesh.

Usage: Tools > Execute Python Script, select this file.
Edit the CONFIG section below before running.
"""

import unreal
import os

# ============================================================
# CONFIG
# ============================================================

SOURCE_ANIM_PATH  = "/Game/Dollars_8724452-uhd_2160_4096_25fps_2026_02_13_14_02_30_BS_Anim.Dollars_8724452-uhd_2160_4096_25fps_2026_02_13_14_02_30_BS_Anim"
MAPPING_FILE_PATH = "e:/arkit_mapping.txt"
TARGET_MESH_PATH  = "/Game/SampleHead.SampleHead"
OUTPUT_PATH       = "/Game"
OUTPUT_NAME       = "Retargeted_FaceAnim"

# ============================================================
# CORE FUNCTIONS
# ============================================================

def read_mapping_file(file_path):
    mappings = []
    seen_morph = set()
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split(None, 1)
            if len(parts) < 2:
                continue
            arkit_name, morph_name = parts[0].strip(), parts[1].strip()
            if morph_name in seen_morph:
                continue
            seen_morph.add(morph_name)
            mappings.append((arkit_name, morph_name))
    return mappings


def get_morph_target_names(skeletal_mesh):
    return [mt.get_name() for mt in skeletal_mesh.get_editor_property("morph_targets")]


def validate_mappings(mappings, available_morphs, log_fn):
    available_set = set(available_morphs)
    valid = []
    for arkit_name, morph_name in mappings:
        if morph_name not in available_set:
            log_fn("Morph target not found: {} (ARKit: {})".format(morph_name, arkit_name), "warning")
            continue
        valid.append((arkit_name, morph_name))
    return valid


def get_anim_length(anim_seq):
    try:
        length = anim_seq.get_editor_property("sequence_length")
        if length is not None and length > 0:
            return float(length)
    except Exception:
        pass
    try:
        num_frames = anim_seq.get_editor_property("number_of_sampled_keys")
        rate = anim_seq.get_editor_property("target_frame_rate")
        fps = float(rate.numerator) / float(rate.denominator)
        return float(max(num_frames - 1, 1)) / fps
    except Exception:
        return None


def sample_float_curve(anim_seq, curve_name):
    anim_lib = unreal.AnimationLibrary
    if not anim_lib.does_curve_exist(anim_seq, curve_name, unreal.RawCurveTrackTypes.RCT_FLOAT):
        return [], []
    num_frames = anim_lib.get_num_frames(anim_seq)
    if num_frames <= 0:
        return [], []
    times  = [anim_lib.get_time_at_frame(anim_seq, i) for i in range(num_frames)]
    values = [anim_lib.get_float_value_at_time(anim_seq, curve_name, t) for t in times]
    return times, values


def delete_asset_if_exists(asset_path):
    if unreal.EditorAssetLibrary.does_asset_exist(asset_path):
        unreal.EditorAssetLibrary.delete_asset(asset_path)


# ============================================================
# MAIN
# ============================================================

def run(source_anim_path, mapping_file_path, target_mesh_path,
        output_path, output_name):

    def log(msg, level="info"):
        if level == "warning":
            unreal.log_warning(msg)
        elif level == "error":
            unreal.log_error(msg)
        else:
            unreal.log(msg)

    # ---- validate ----
    if not os.path.isfile(mapping_file_path):
        log("Mapping file not found: {}".format(mapping_file_path), "error")
        return False

    source_anim = unreal.EditorAssetLibrary.load_asset(source_anim_path)
    if source_anim is None or not isinstance(source_anim, unreal.AnimSequence):
        log("Invalid source AnimSequence: {}".format(source_anim_path), "error")
        return False

    target_mesh = unreal.EditorAssetLibrary.load_asset(target_mesh_path)
    if target_mesh is None or not isinstance(target_mesh, unreal.SkeletalMesh):
        log("Invalid target SkeletalMesh: {}".format(target_mesh_path), "error")
        return False

    # ---- mapping ----
    mappings = read_mapping_file(mapping_file_path)
    if not mappings:
        log("Mapping file is empty or has no valid entries", "error")
        return False

    available_morphs = get_morph_target_names(target_mesh)
    log("Target mesh: {} morph targets".format(len(available_morphs)))

    valid_mappings = validate_mappings(mappings, available_morphs, log)
    if not valid_mappings:
        log("No valid mappings after filtering", "error")
        return False

    log("{} valid mappings loaded".format(len(valid_mappings)))

    # ---- source anim ----
    anim_length = get_anim_length(source_anim)
    if anim_length is None:
        log("Could not determine animation length", "error")
        return False

    num_frames = unreal.AnimationLibrary.get_num_frames(source_anim)
    log("Source animation: {:.4f}s, {} frames".format(anim_length, num_frames))

    remappable = [
        (a, m) for a, m in valid_mappings
        if unreal.AnimationLibrary.does_curve_exist(
            source_anim, a, unreal.RawCurveTrackTypes.RCT_FLOAT)
    ]
    if not remappable:
        log("No ARKit curve names from the mapping found in source AnimSequence", "error")
        return False

    log("{}/{} curves found in source".format(len(remappable), len(valid_mappings)))

    # ---- create output AnimSequence ----
    skeleton    = target_mesh.get_editor_property("skeleton")
    asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
    anim_lib    = unreal.AnimationLibrary
    output_full = "{}/{}".format(output_path, output_name)

    delete_asset_if_exists(output_full)

    anim_factory = unreal.AnimSequenceFactory()
    anim_factory.set_editor_property("target_skeleton", skeleton)
    new_anim = asset_tools.create_asset(
        asset_name=output_name,
        package_path=output_path,
        asset_class=unreal.AnimSequence,
        factory=anim_factory,
    )
    if new_anim is None:
        log("Failed to create output AnimSequence", "error")
        return False

    ctrl = new_anim.controller
    ctrl.open_bracket("Set animation length")
    ctrl.set_play_length(anim_length)
    ctrl.close_bracket()

    # ---- sample ----
    log("Sampling source curves...")
    sampled = []
    for arkit_name, morph_name in remappable:
        times, values = sample_float_curve(source_anim, arkit_name)
        if times:
            sampled.append((morph_name, times, values))
        else:
            log("No samples for '{}', skipped".format(arkit_name), "warning")

    if not sampled:
        log("No curve data could be sampled", "error")
        return False

    # ---- write (batched) ----
    with unreal.ScopedSlowTask(len(sampled), "Writing remapped curves...") as task:
        task.make_dialog(True)
        ctrl = new_anim.controller
        ctrl.open_bracket("Remap curves")
        try:
            for i, (morph_name, times, values) in enumerate(sampled):
                task.enter_progress_frame(
                    1, "Writing: {} ({}/{})".format(morph_name, i + 1, len(sampled)))
                anim_lib.add_curve(new_anim, morph_name,
                                   curve_type=unreal.RawCurveTrackTypes.RCT_FLOAT)
                try:
                    anim_lib.add_float_curve_keys(new_anim, morph_name, times, values)
                except Exception:
                    for t, v in zip(times, values):
                        anim_lib.add_float_curve_key(new_anim, morph_name, t, v)
        finally:
            ctrl.close_bracket()

    unreal.EditorAssetLibrary.save_asset(output_full)

    skipped = len(remappable) - len(sampled)
    log("Done! {}/{} curves remapped -> {}".format(len(sampled), len(remappable), output_full),
        "info")
    if skipped:
        log("{} curves skipped".format(skipped), "warning")
    return True


run(SOURCE_ANIM_PATH, MAPPING_FILE_PATH, TARGET_MESH_PATH, OUTPUT_PATH, OUTPUT_NAME)

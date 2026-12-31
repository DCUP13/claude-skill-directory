"""Extract the redistributable rest geometry from the two attributed sources."""

import argparse
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np


def glb(data):
    size = int.from_bytes(data[12:16], "little")
    doc = json.loads(data[20 : 20 + size])
    binary = data[28 + size :]

    def accessor(index):
        spec = doc["accessors"][index]
        view = doc["bufferViews"][spec["bufferView"]]
        offset = view.get("byteOffset", 0) + spec.get("byteOffset", 0)
        components = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[spec["type"]]
        dtype = {5126: "<f4", 5125: "<u4", 5123: "<u2"}[spec["componentType"]]
        return np.frombuffer(binary, dtype, spec["count"] * components, offset).reshape(
            -1, components
        )

    return doc, accessor


def build(mint, rig, output):
    doc, attr = glb(mint.read_bytes())
    main = doc["meshes"][0]["primitives"][0]
    positions = attr(main["attributes"]["POSITION"])
    faces = attr(main["indices"]).reshape(-1, 3)
    prefix = "human-muscle-rig-1.0.0/human-muscle-rig"
    with ZipFile(rig) as archive:
        meta = json.loads(archive.read(prefix + ".json"))
        doc, attr = glb(archive.read(prefix + ".glb"))
    part = doc["meshes"][0]["primitives"][1]
    attributes = part["attributes"]
    tip = attr(attributes["TEXCOORD_0"])
    groups = (tip[:, 0] * 512).astype(np.int32)
    tris = attr(part["indices"]).reshape(-1, 3)
    selected = np.isin(groups, [3, 4, 5, 6, 7, 11, 12, 13, 14, 15, 16, 19])
    used, inverse = np.unique(tris[selected[tris].all(axis=1)], return_inverse=True)
    joints = {joint["name"]: joint for joint in meta["joints"]}
    tags = ["upper_arm_l", "upper_arm_r", "forearm_l", "forearm_r"]
    axes = [
        [
            joints[f"scapula_{side}"]["dof"][axis]
            for axis in ("upward", "elevation", "protraction")
        ]
        for side in ("l", "r")
    ]
    rhythm = meta["drivers"]["shoulder_rhythm"]
    np.savez_compressed(
        output,
        body=positions,
        faces=faces,
        bones=attr(attributes["POSITION"])[used],
        bone_normals=attr(attributes["NORMAL"])[used],
        bone_faces=inverse.reshape(-1, 3).astype("u4"),
        bone_groups=groups[used].astype("u1"),
        bone_tint=tip[used, 1],
        anchors=[joints[name]["position"] for name in tags],
        scapula_axes=axes,
        rhythm=[rhythm[key] for key in ("from", "share", "limit")],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mint_glb", type=Path)
    parser.add_argument("rig_zip", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    build(args.mint_glb, args.rig_zip, args.out)

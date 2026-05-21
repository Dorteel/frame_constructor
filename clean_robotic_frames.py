#!/usr/bin/env python3

from pathlib import Path
import csv
import sys

import yaml
from nltk.corpus import framenet as fn
from nltk.corpus.reader.framenet import FramenetError


def collect_lists(data):
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        frames = []
        for value in data.values():
            frames.extend(collect_lists(value))
        return frames
    return []


def load_frame_list(path):
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"YAML file not found: {path}")

    with path.open("r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh)

    if isinstance(data, dict):
        data = collect_lists(data)

    if not isinstance(data, list):
        raise ValueError(f"Expected a YAML list in {path}, got {type(data).__name__}")

    return [str(item) for item in data]


def save_frame_library_csv(frame_names, output_path):
    missing_frames = []

    with Path(output_path).open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(
            fh,
            fieldnames=["frame_name", "frame_description", "frame_elements", "lexical_units"],
        )
        writer.writeheader()

        for frame_name in sorted(frame_names):
            try:
                frame = fn.frame(frame_name)
            except FramenetError:
                missing_frames.append(frame_name)
                continue

            writer.writerow({
                "frame_name": frame.name,
                "frame_description": frame.definition,
                "frame_elements": "; ".join(frame.FE.keys()),
                "lexical_units": "; ".join(frame.lexUnit.keys()),
            })

    return missing_frames


def compare_frames(path_a, path_b):
    frames_a = set(load_frame_list(path_a))
    frames_b = set(load_frame_list(path_b))

    only_in_a = sorted(frames_a - frames_b)
    only_in_b = sorted(frames_b - frames_a)
    both = sorted(frames_a & frames_b)

    return {
        "path_a": str(path_a),
        "path_b": str(path_b),
        "only_in_a": only_in_a,
        "only_in_b": only_in_b,
        "both": both,
    }


def create_venn_diagram(frames_a, frames_b, label_a, label_b, output_path):
    try:
        from matplotlib_venn import venn2
        from matplotlib import pyplot as plt
    except ModuleNotFoundError:
        print("Skipping Venn diagram: matplotlib_venn is not installed.")
        return False

    plt.figure(figsize=(6, 6))
    venn2([set(frames_a), set(frames_b)], set_labels=(label_a, label_b))
    plt.title("Robotic Frames Comparison")
    plt.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close()
    return True


def print_report(report):
    print("Robotic frames comparison report")
    print("================================")
    print(f"File A: {report['path_a']}")
    print(f"File B: {report['path_b']}")
    print(f"Frames in both: {len(report['both'])}")
    print(f"Frames only in A: {len(report['only_in_a'])}")
    print(f"Frames only in B: {len(report['only_in_b'])}")
    print()

    if report["both"]:
        print("Frames in both:")
        for frame in report["both"]:
            print(f"  - {frame}")
        print()

    if report["only_in_a"]:
        print(f"Frames only in {Path(report['path_a']).name}:")
        for frame in report["only_in_a"]:
            print(f"  - {frame}")
        print()

    if report["only_in_b"]:
        print(f"Frames only in {Path(report['path_b']).name}:")
        for frame in report["only_in_b"]:
            print(f"  - {frame}")
        print()


def main(argv=None):
    argv = argv or sys.argv[1:]
    base_dir = Path(__file__).resolve().parent

    if len(argv) == 2:
        path_a = Path(argv[0])
        path_b = Path(argv[1])
    else:
        path_a = base_dir / "robotic_frames_chatgpt.yaml"
        path_b = base_dir / "robotic_frames_gemini.yaml"

    report = compare_frames(path_a, path_b)
    print_report(report)

    all_frames = set(report["only_in_a"] + report["only_in_b"] + report["both"])
    csv_path = base_dir / "robotic_frame_library.csv"
    missing_frames = save_frame_library_csv(all_frames, csv_path)
    print(f"Robotic frame library CSV saved to: {csv_path}")

    if missing_frames:
        print("Frames not found in FrameNet:")
        for frame in missing_frames:
            print(f"  - {frame}")

    output_path = base_dir / "robotic_frames_comparison_venn.png"
    saved_venn = create_venn_diagram(report["only_in_a"] + report["both"], report["only_in_b"] + report["both"], Path(path_a).name, Path(path_b).name, output_path)
    if saved_venn:
        print(f"Venn diagram saved to: {output_path}")


if __name__ == "__main__":
    main()

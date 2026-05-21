import amrlib
import csv
import penman
import yaml
from nltk.corpus import framenet as fn
from nltk.corpus.reader.framenet import FramenetError
from frame_semantic_transformer import FrameSemanticTransformer


def create_robotic_frame_library(yaml_path="robotic_frames.yaml", csv_path="robotic_frame_library.csv"):
    with open(yaml_path, "r", encoding="utf-8") as file:
        data = yaml.safe_load(file)

    frame_names = set(data.get("core_robotics_frames", []))
    for frames in data.get("robotics_frames", {}).values():
        frame_names.update(frames)

    library = {"frames": {}, "flags": {"missing_frames": []}}
    for name in sorted(frame_names):
        try:
            frame = fn.frame(name)
            library["frames"][name] = {
                "id": frame.ID,
                "name": frame.name,
                "definition": frame.definition,
                "frame_elements": list(frame.FE.keys()),
                "lexical_units": list(frame.lexUnit.keys()),
            }
        except FramenetError:
            library["flags"]["missing_frames"].append(name)

    with open(csv_path, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["frame_name", "frame_elements", "lexical_units", "description"],
        )
        writer.writeheader()
        for frame in library["frames"].values():
            writer.writerow({
                "frame_name": frame["name"],
                "frame_elements": "; ".join(frame["frame_elements"]),
                "lexical_units": "; ".join(frame["lexical_units"]),
                "description": frame["definition"],
            })

    library["flags"]["has_missing_frames"] = bool(library["flags"]["missing_frames"])
    if library["flags"]["has_missing_frames"]:
        print("Missing frames:", ", ".join(library["flags"]["missing_frames"]))

    return library


def extract_amr(text):
    stog = amrlib.load_stog_model(device="cpu")
    graphs = stog.parse_sents([text])
    print(graphs[0])


def extract_frames(text):
    fst = FrameSemanticTransformer("small", use_gpu=False)

    result = fst.detect_frames(text)

    print("Sentence:", result.sentence)

    for frame in result.frames:
        print("\nFRAME:", frame.name)
        print("Trigger location:", frame.trigger_location)

        for fe in frame.frame_elements:
            print(f"  {fe.name}: {fe.text}")


    for frame in result.frames:
        print(frame)
        print(vars(frame))

if __name__ == '__main__':
    text = "Your task is to clean the room by removing objects from the floor. You need to remove the trash and any clothes you might find"
    robotic_framenet = create_robotic_frame_library()
    # print(robotic_framenet)
    # extract_frames(text)

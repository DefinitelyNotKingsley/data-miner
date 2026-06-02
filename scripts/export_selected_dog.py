import argparse
import csv
import shutil
from collections import defaultdict
from pathlib import Path

import ijson
from tqdm import tqdm

SENTENCES_JSON = Path("data/sentences.json")
CANDIDATE_VIDEOS_CSV = Path("outputs/candidate_videos.csv")
OUTPUT_DIR = Path("selected_dataset")


def safe_name(name):
    return "".join(c if c.isalnum() or c in " _-" else "_" for c in name).strip()


parser = argparse.ArgumentParser()
parser.add_argument("--dog", required=True, help="channel/dog name to export")
parser.add_argument("--max-videos", type=int, default=6)
parser.add_argument("--copy", action="store_true", help="actually copy wav files")
args = parser.parse_args()

dog_name = args.dog
safe_dog_name = safe_name(dog_name)

selected_videos = []

with open(CANDIDATE_VIDEOS_CSV) as f:
    reader = csv.DictReader(f)
    for row in reader:
        if row["channel_name"] == dog_name:
            selected_videos.append(row)

selected_videos = selected_videos[: args.max_videos]

if not selected_videos:
    raise ValueError(f"No videos found for dog/channel: {dog_name}")

video_ids = {row["video_identifier"] for row in selected_videos}
video_order = {row["video_identifier"]: i + 1 for i, row in enumerate(selected_videos)}
video_meta = {row["video_identifier"]: row for row in selected_videos}

dog_dir = OUTPUT_DIR / safe_dog_name
dog_dir.mkdir(parents=True, exist_ok=True)

manifest_rows = []

print(f"Exporting dog/channel: {dog_name}")
print(f"Selected videos: {len(selected_videos)}")

with open(SENTENCES_JSON, "rb") as f:
    for bark in tqdm(ijson.items(f, "item")):
        video_id = bark.get("video_identifier")

        if video_id not in video_ids:
            continue

        audio_path = bark.get("audio_path")
        if not audio_path:
            continue

        video_num = video_order[video_id]
        video_folder = dog_dir / f"video{video_num}"
        video_folder.mkdir(parents=True, exist_ok=True)

        src = Path(audio_path)
        dst = video_folder / src.name

        if args.copy:
            if src.exists():
                shutil.copy2(src, dst)
            else:
                print(f"Missing file: {src}")

        meta = video_meta[video_id]

        manifest_rows.append({
            "dog_name": dog_name,
            "video_folder": f"video{video_num}",
            "video_identifier": video_id,
            "video_path": meta.get("video_path"),
            "audio_path": audio_path,
            "copied_audio_path": str(dst),
            "title": meta.get("title"),
            "upload_date": meta.get("upload_date"),
            "bark_count": meta.get("bark_count"),
            "breed": meta.get("breed"),
        })

manifest_rows.sort(key=lambda x: (x["video_folder"], x["audio_path"]))
manifest_path = dog_dir / "manifest.csv"

with open(manifest_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=[
        "dog_name",
        "video_folder",
        "video_identifier",
        "video_path",
        "audio_path",
        "copied_audio_path",
        "title",
        "upload_date",
        "bark_count",
        "breed",
    ])
    writer.writeheader()
    writer.writerows(manifest_rows)

print(f"Saved manifest: {manifest_path}")

if args.copy:
    print(f"Copied WAV files into: {dog_dir}")
else:
    print("Dry run only. Add --copy to actually copy WAV files.")

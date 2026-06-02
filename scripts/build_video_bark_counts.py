import csv
from collections import Counter
from pathlib import Path

import ijson
from tqdm import tqdm

BARKS_JSON = Path("data/sentences.json")
OUTPUT_CSV = Path("outputs/video_bark_counts.csv")

OUTPUT_CSV.parent.mkdir(parents=True, exist_ok=True)

counts = Counter()

print("Counting bark clips per video...")

with open(BARKS_JSON, "rb") as f:
    for item in tqdm(ijson.items(f, "item")):
        video_id = item.get("video_identifier")
        if video_id:
            counts[video_id] += 1

print(f"Found {len(counts)} videos with bark clips.")

with open(OUTPUT_CSV, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["video_identifier", "bark_count"])

    for video_id, count in counts.items():
        writer.writerow([video_id, count])

print(f"Saved to {OUTPUT_CSV}")
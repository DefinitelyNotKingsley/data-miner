import csv
from collections import defaultdict

import ijson
from tqdm import tqdm

VIDEOS_JSON = "data/raw_videos.json"
COUNTS_CSV = "outputs/video_bark_counts.csv"

MIN_VIDEOS = 6
MIN_BARKS = 5
MAX_BARKS = 20

bark_counts = {}

with open(COUNTS_CSV) as f:
    reader = csv.DictReader(f)
    for row in reader:
        bark_counts[row["video_identifier"]] = int(row["bark_count"])

print(f"Loaded {len(bark_counts)} bark counts")

channels = defaultdict(list)

with open(VIDEOS_JSON, "rb") as f:
    for video in tqdm(ijson.items(f, "item")):
        video_id = video.get("video_identifier")

        if not video_id:
            continue

        bark_count = bark_counts.get(video_id, 0)

        if not (MIN_BARKS <= bark_count <= MAX_BARKS):
            continue

        channel = video.get("channel_name")
        if not channel:
            continue

        channels[channel].append({
            "channel_name": channel,
            "video_identifier": video_id,
            "title": video.get("title"),
            "upload_date": video.get("upload_date"),
            "video_path": video.get("video_path"),
            "bark_count": bark_count,
            "breed": video.get("breed"),
            "sex": video.get("sex"),
            "age": video.get("age"),
        })

candidate_rows = []

for channel, videos in channels.items():
    if len(videos) >= MIN_VIDEOS:
        candidate_rows.extend(videos)

with open("outputs/candidate_videos.csv", "w", newline="") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=[
            "channel_name",
            "video_identifier",
            "title",
            "upload_date",
            "video_path",
            "bark_count",
            "breed",
            "sex",
            "age",
        ],
    )
    writer.writeheader()
    writer.writerows(candidate_rows)

with open("outputs/candidate_channels.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow([
        "channel_name",
        "num_qualifying_videos",
        "total_qualifying_barks",
        "avg_barks_per_video",
        "breed",
    ])

    for channel, videos in sorted(channels.items(), key=lambda x: len(x[1]), reverse=True):
        if len(videos) < MIN_VIDEOS:
            continue

        total_barks = sum(v["bark_count"] for v in videos)
        avg_barks = total_barks / len(videos)
        breed = videos[0].get("breed")

        writer.writerow([
            channel,
            len(videos),
            total_barks,
            round(avg_barks, 2),
            breed,
        ])

print("Saved outputs/candidate_channels.csv")
print("Saved outputs/candidate_videos.csv")

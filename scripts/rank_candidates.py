import csv

INPUT_CSV = "outputs/candidate_channels.csv"
OUTPUT_CSV = "outputs/ranked_channels.csv"

rows = []

with open(INPUT_CSV) as f:
    reader = csv.DictReader(f)

    for row in reader:
        num_videos = int(row["num_qualifying_videos"])
        total_barks = int(row["total_qualifying_barks"])
        avg_barks = float(row["avg_barks_per_video"])

        score = (
            num_videos * 2
            + total_barks * 0.05
            + avg_barks * 3
        )

        row["fingerprinting_score"] = round(score, 2)
        rows.append(row)

rows.sort(key=lambda x: float(x["fingerprinting_score"]), reverse=True)

with open(OUTPUT_CSV, "w", newline="") as f:
    fieldnames = [
        "channel_name",
        "fingerprinting_score",
        "num_qualifying_videos",
        "total_qualifying_barks",
        "avg_barks_per_video",
        "breed",
    ]

    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)

print(f"Saved {OUTPUT_CSV}")

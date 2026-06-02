import argparse
import csv

parser = argparse.ArgumentParser()
parser.add_argument("--query", required=True)
args = parser.parse_args()

query = args.query.lower()

with open("outputs/ranked_channels.csv") as f:
    reader = csv.DictReader(f)

    matches = []

    for row in reader:
        name = row["channel_name"].lower()
        breed = (row["breed"] or "").lower()

        if query in name or query in breed:
            matches.append(row)

for row in matches[:30]:
    print(
        f'{row["channel_name"]} | '
        f'score={row["fingerprinting_score"]} | '
        f'videos={row["num_qualifying_videos"]} | '
        f'barks={row["total_qualifying_barks"]} | '
        f'avg={row["avg_barks_per_video"]} | '
        f'breed={row["breed"]}'
    )

print(f"\nFound {len(matches)} matches.")

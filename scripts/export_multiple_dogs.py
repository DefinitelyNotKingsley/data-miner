import argparse
import csv
import subprocess

parser = argparse.ArgumentParser()
parser.add_argument("--top", type=int, default=10)
parser.add_argument("--max-videos", type=int, default=6)
parser.add_argument("--copy", action="store_true")
args = parser.parse_args()

dogs = []

with open("outputs/ranked_channels.csv") as f:
    reader = csv.DictReader(f)
    for row in reader:
        dogs.append(row["channel_name"])

selected = dogs[: args.top]

print(f"Exporting top {len(selected)} dogs...")

for dog in selected:
    print(f"\n=== Exporting {dog} ===")

    cmd = [
        "python3",
        "scripts/export_selected_dog.py",
        "--dog",
        dog,
        "--max-videos",
        str(args.max_videos),
    ]

    if args.copy:
        cmd.append("--copy")

    subprocess.run(cmd, check=True)

print("\nDone.")

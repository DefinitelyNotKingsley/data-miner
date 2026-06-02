import ijson
from pathlib import Path

VIDEO_PATH = Path("data/raw_videos.json")
BARK_PATH = Path("data/sentences.json")


def print_first_items(path, n=2):
    print(f"\nReading: {path}")

    with open(path, "rb") as f:
        items = ijson.items(f, "item")

        for i, item in enumerate(items):
            print(f"\n--- item {i + 1} ---")
            print(item)

            if i + 1 >= n:
                break


print_first_items(VIDEO_PATH, n=2)
print_first_items(BARK_PATH, n=2)
"""Half-open ranges at 30 fps. The original recording runs from the first title."""

import csv
from pathlib import Path

# The V6 edit had only a single frame between Enter and the first moving copies.
old_local = {0: 0, 9: 19, 37: 47, 96: 60, 105: 61, 129: 96, 153: 132}

with open("shots.csv") as stream:
    shots = list(csv.DictReader(stream))
with open("sources.csv") as stream:
    sources = {row["id"] for row in csv.DictReader(stream)}

with Path("out/frames.csv").open("w") as stream:
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(
        [
            "local_in",
            "local_out",
            "v6_in",
            "v6_out",
            "v7_in",
            "v7_out",
            "dylan_in",
            "dylan_out",
            "stem_start_sample",
            "stem_end_sample",
            "period",
            "shot",
            "labour",
            "source",
        ]
    )
    cursor = 0
    for entry in shots:
        a, b = int(entry["start"]), int(entry["end"])
        assert a == cursor < b and set(entry["source"].split("+")) <= sources
        writer.writerow(
            [
                a,
                b,
                old_local.get(a, a) + 759,
                old_local.get(b, b) + 759,
                a + 939,
                b + 939,
                f"{(759+a)/30:.6f}",
                f"{(759+b)/30:.6f}",
                a * 1600,
                b * 1600,
                entry["period"],
                entry["shot"],
                entry["labour"],
                entry["source"],
            ]
        )
        cursor = b
    assert cursor == 1140

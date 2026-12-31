from pathlib import Path
import json


def stamp(frame):
    seconds, ms = divmod(round(frame * 1000 / 30), 1000)
    minutes, seconds = divmod(seconds, 60)
    return f"00:{minutes:02}:{seconds:02},{ms:03}"


data = json.loads(Path("math/events.json").read_text())
rows = data["comparison"]
for event in data["events"]:
    rows.append((event["at"], "\n".join(event["srt"])))
rows.append((930, ""))
sections = []
for i, ((start, text), (stop, _)) in enumerate(zip(rows, rows[1:]), 1):
    assert start < stop
    sections.append(f"{i}\n{stamp(start)} --> {stamp(stop)}\n{text}\n")
Path("out/math/v2/insert.srt").write_text("\n".join(sections))

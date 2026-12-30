"""Parse script.md into voice lines (who, tag, say, pad, section) and the voice cast for the epic format."""
import re, pathlib
HERE = pathlib.Path(__file__).resolve().parent

VOICES = {
    "N": {"voice": "am_michael+am_puck", "speed": 0.98, "pitch": 0, "room": 0.03},
    "PHILIP": {"voice": "bm_george", "speed": 1.0, "pitch": -2.2, "body": 3.5, "room": 0.08},
    "ALEX_Y": {"voice": "am_puck", "speed": 1.06, "pitch": 2.6, "room": 0.05},
    "ALEXANDER": {"voice": "am_fenrir", "speed": 1.0, "pitch": -0.3, "body": 2.5, "room": 0.07},
    "OLYMPIAS": {"voice": "bf_emma", "speed": 0.95, "pitch": -0.6, "room": 0.12},
    "ARISTOTLE": {"voice": "bm_fable", "speed": 0.93, "pitch": -1.6, "age": True, "room": 0.06},
    "CLEITUS": {"voice": "am_eric", "speed": 1.02, "pitch": -1.8, "body": 3, "room": 0.09},
    "DARIUS": {"voice": "am_onyx", "speed": 0.95, "pitch": -2.6, "body": 4, "room": 0.2},
    "PORUS": {"voice": "am_echo", "speed": 0.9, "pitch": -2.2, "body": 3, "room": 0.08},
    "COENUS": {"voice": "bm_lewis", "speed": 0.95, "pitch": -1.2, "age": True, "room": 0.08},
    "OFFICER": {"voice": "am_liam", "speed": 0.95, "pitch": -0.5, "room": 0.05},
}
PADS = {"Remember that horse.": 0.3, "Your father is dead.": 0.7, "Silence.": 1.1, "Cleitus is dead before he hits the floor.": 0.6, "To the strongest.": 0.9,
        "You pour it onto the sand. If they can't drink, neither will you.": 0.4}

def parse():
    lines, sec, chap = [], "Hook", {}
    for raw in (HERE / "script.md").read_text().splitlines():
        m = re.match(r"## (.+)", raw)
        if m: sec = m.group(1); continue
        m = re.match(r"([A-Z]+) \{(\w+)\}: (.+)", raw.strip())
        if not m: continue
        who, tag, say = m.groups()
        cm = re.match(r"Chapter (\d+): (.+)", sec)
        if who == "ALEXANDER" and cm and int(cm.group(1)) <= 3: who = "ALEX_Y"
        lines.append({"who": who, "tag": tag, "say": say, "sec": sec, "pad": PADS.get(say, 0)})
    # room for the chapter cards: a pause after the last line of each section
    for i in range(len(lines) - 1):
        if lines[i + 1]["sec"] != lines[i]["sec"]:
            lines[i]["pad"] += 2.2 if lines[i + 1]["sec"].startswith("Chapter") else 0.6
    return lines

if __name__ == "__main__":
    L = parse(); print(len(L), sum(len(l["say"].split()) for l in L))

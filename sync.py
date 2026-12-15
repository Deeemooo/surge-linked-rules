"""Update only the Rabbit-Spec block of the shared Surge profile."""
import re
from pathlib import Path
from urllib.request import urlopen

RAW = "https://raw.githubusercontent.com/Rabbit-Spec/Surge/"
SOURCE = RAW + "refs/heads/Master/Conf/Spec/Surge-Family.conf"
TARGET = "https://raw.githubusercontent.com/Deeemooo/surge-linked-rules/main/Surge-Shared.conf"
OUTPUT = Path(__file__).with_name("Surge-Shared.conf")
EXPECTED = {
    name: name for name in
    "AIGC Apple Microsoft Telegram Game PayPal YouTube Netflix Spotify TikTok "
    "BiliBili GlobalMedia Proxy".split()
}
EXPECTED.update({"Disney": "Disney+", "ChinaMedia": "DIRECT", "China": "DIRECT",
                 "ChinaCIDR": "DIRECT", "LAN": "DIRECT"})


def render(source):
    section = re.search(r"(?ms)^\[Rule\][ \t]*\n(.*?)(?=^\[|\Z)", source)
    if not section:
        raise ValueError("Missing Rule section")
    names, rules = [], []
    for raw in section[1].splitlines():
        line = raw.strip()
        if not line or line.startswith(("#", ";", "//")):
            continue
        if line == "FINAL,Proxy,dns-failed":
            names.append("FINAL")
            rules.append(line)
            continue
        if line == "RULE-SET,LAN,DIRECT":
            name, policy, endpoint = "LAN", "DIRECT", "LAN"
        else:
            match = re.fullmatch(
                r"RULE-SET," + re.escape(RAW) +
                r"(?:refs/heads/)?Master/Rules/([A-Za-z0-9]+)\.list,([A-Za-z+]+)", line)
            if not match:
                raise ValueError("Unexpected rule; review the upstream change")
            name, policy = match.groups()
            if name == "LAN" or EXPECTED.get(name) != policy:
                raise ValueError("Unexpected policy mapping")
            ref = "refs/heads/Master" if name == "China" else "Master"
            endpoint = f"{RAW}{ref}/Rules/{name}.list"
        names.append(name)
        rules.append(f"RULE-SET,{endpoint},{policy}")

    if sorted(names) != sorted([*EXPECTED, "FINAL"]):
        raise ValueError("A rule is missing, duplicated or unrecognized")
    if names[-5:] != ["Proxy", "China", "LAN", "ChinaCIDR", "FINAL"]:
        raise ValueError("Routing tail changed; review before publishing")
    return "\n".join(rules)


def update(profile, source):
    start, end = "# BEGIN Rabbit-Spec\n", "\n# END Rabbit-Spec"
    if profile.count(start) != 1 or profile.count(end) != 1:
        raise ValueError("Expected exactly one Rabbit-Spec block")
    head, old = profile.split(start)
    if end not in old or head.splitlines()[0] != f"#!MANAGED-CONFIG {TARGET} interval=86400 strict=false":
        raise ValueError("Invalid profile or block boundaries")
    _, tail = old.split(end)
    if head.rsplit("\n[", 1)[-1].splitlines()[0] != "Rule]":
        raise ValueError("Block moved outside the Rule section")
    if "\nFINAL," in head or "\nFINAL," in tail:
        raise ValueError("Duplicate FINAL")
    return head + start + render(source) + end + tail


if __name__ == "__main__":
    with urlopen(SOURCE, timeout=25) as response:
        if response.geturl() != SOURCE or response.status != 200:
            raise ValueError("Unexpected upstream response")
        data = response.read(262145)
    if len(data) > 262144:
        raise ValueError("Oversized manifest")
    original = OUTPUT.read_text(encoding="utf-8")
    result = update(original, data.decode("utf-8-sig").replace("\r\n", "\n"))
    if original != result:
        OUTPUT.write_text(result, encoding="utf-8")

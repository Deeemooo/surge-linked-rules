"""Produce a rule-only Surge include from the public Rabbit-Spec Family manifest."""
import re
from pathlib import Path
from urllib.request import urlopen

RAW = "https://raw.githubusercontent.com/Rabbit-Spec/Surge/"
SOURCE = RAW + "refs/heads/Master/Conf/Spec/Surge-Family.conf"
TARGET = "https://raw.githubusercontent.com/Deeemooo/surge-linked-rules/main/Rules.conf"
OUTPUT = Path(__file__).with_name("Rules.conf")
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
    groups = sorted(set(EXPECTED.values()) - {"DIRECT"})
    return "\n".join([
        f"#!MANAGED-CONFIG {TARGET} interval=86400 strict=false",
        "# Source: " + SOURCE,
        "# Include [Rule] only. The local profile supplies the actual policies.",
        "[Proxy Group]",
        *(f"{p} = select, REJECT" for p in groups),
        "",
        "[Rule]",
        *rules,
        "",
    ])


if __name__ == "__main__":
    with urlopen(SOURCE, timeout=25) as response:
        if response.geturl() != SOURCE or response.status != 200:
            raise ValueError("Unexpected upstream response")
        data = response.read(262145)
    if len(data) > 262144:
        raise ValueError("Oversized manifest")
    body = render(data.decode("utf-8-sig").replace("\r\n", "\n"))
    OUTPUT.write_text(body, encoding="utf-8")

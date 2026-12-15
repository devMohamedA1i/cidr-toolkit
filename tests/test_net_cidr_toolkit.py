import json

from net_cidr_toolkit import RadixLookup, aggregate, split_network
from net_cidr_toolkit.cli import main


def test_split_and_aggregate():
    assert split_network("192.168.0.0/24", 26) == [
        "192.168.0.0/26",
        "192.168.0.64/26",
        "192.168.0.128/26",
        "192.168.0.192/26",
    ]
    assert aggregate(["10.0.0.0/25", "10.0.0.128/25"]) == ["10.0.0.0/24"]


def test_radix_longest_prefix():
    lookup = RadixLookup()
    lookup.insert("10.0.0.0/8", "corp")
    lookup.insert("10.1.0.0/16", "branch")
    lookup.insert("2001:db8::/32", "v6-net")
    assert lookup.lookup("10.1.2.3") == "branch"
    assert lookup.lookup("10.9.9.9") == "corp"
    assert lookup.lookup("8.8.8.8") is None
    assert lookup.lookup("2001:db8:1::1") == "v6-net"


def test_cli(capsys):
    assert main(["split", "10.0.0.0/24", "--new-prefix", "26", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload[0] == "10.0.0.0/26"

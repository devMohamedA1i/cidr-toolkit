# net-cidr-toolkit

IPv4/IPv6 CIDR subnet splitter, supernet aggregator, and binary radix-trie longest-prefix lookup. Built with Python for networking, protocols, proxies, and parsers, it is designed to run locally and be exercised entirely offline in tests.

## Problem

Address planning needs splitting, collapsing, and fast prefix lookups. This toolkit wraps the stdlib `ipaddress` for split/aggregate and adds a per-family binary trie for longest-prefix matching.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Split a /24 into /26s:

```bash
net-cidr-toolkit split 192.168.0.0/24 --new-prefix 26 --json
```

3. Longest-prefix lookup:

```bash
net-cidr-toolkit lookup 10.1.2.3 --route 10.0.0.0/8=corp --route 10.1.0.0/16=branch
```

## Architecture

Splitting uses `subnets()`, aggregation uses `collapse_addresses` per family. The radix trie stores values at prefix nodes and returns the deepest match along the address bits (32 or 128 steps).

## Usage

```python
from net_cidr_toolkit import RadixLookup

lookup = RadixLookup()
lookup.insert("10.0.0.0/8", "corp")
print(lookup.lookup("10.1.2.3"))
```

CLI commands: `split CIDR --new-prefix N`, `aggregate CIDR...`, and `lookup IP [--route CIDR=value]...`, each with `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).

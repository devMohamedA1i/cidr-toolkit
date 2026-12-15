"""CLI for net-cidr-toolkit."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import RadixLookup, address_count, aggregate, split_network


def build_parser():
    p = argparse.ArgumentParser(
        prog="net-cidr-toolkit", description="CIDR splitting, aggregation, and lookup tools."
    )
    sub = p.add_subparsers(dest="command", required=True)
    split = sub.add_parser("split", help="split a network into subnets")
    split.add_argument("cidr")
    split.add_argument("--new-prefix", type=int, required=True)
    split.add_argument("--json", action="store_true")
    agg = sub.add_parser("aggregate", help="collapse networks")
    agg.add_argument("cidrs", nargs="+")
    agg.add_argument("--json", action="store_true")
    look = sub.add_parser("lookup", help="longest-prefix lookup")
    look.add_argument("ip")
    look.add_argument("--route", action="append", default=[], help="CIDR=value route (repeatable)")
    look.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.command == "split":
            result = split_network(args.cidr, args.new_prefix)
        elif args.command == "aggregate":
            result = aggregate(args.cidrs)
        else:
            lookup = RadixLookup()
            for route in args.route:
                cidr, _, value = route.partition("=")
                lookup.insert(cidr, value)
            result = {
                "ip": args.ip,
                "value": lookup.lookup(args.ip),
                "addresses_in_route": address_count(args.route[0].split("=")[0])
                if args.route
                else None,
            }
            print(json.dumps(result, indent=2) if args.json else result)
            return 0
        print(json.dumps(result, indent=2) if args.json else "\n".join(result))
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

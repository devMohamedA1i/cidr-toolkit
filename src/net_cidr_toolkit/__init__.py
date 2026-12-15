"""CIDR splitting, aggregation, and radix lookup."""

from .core import RadixLookup, address_count, aggregate, network_contains, split_network

__version__ = "0.1.0"
__all__ = ["RadixLookup", "address_count", "aggregate", "network_contains", "split_network"]

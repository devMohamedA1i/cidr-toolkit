"""IPv4/IPv6 CIDR splitting, aggregation, and radix-trie lookup."""

from __future__ import annotations

import ipaddress


def split_network(cidr, new_prefix):
    network = ipaddress.ip_network(str(cidr), strict=False)
    new_prefix = int(new_prefix)
    if new_prefix < network.prefixlen or new_prefix > network.max_prefixlen:
        raise ValueError(f"new prefix {new_prefix} out of range for {cidr}")
    return [str(n) for n in network.subnets(new_prefix=new_prefix)]


def aggregate(cidrs):
    networks = [ipaddress.ip_network(str(c), strict=False) for c in cidrs or []]
    v4 = [n for n in networks if n.version == 4]
    v6 = [n for n in networks if n.version == 6]
    return sorted(
        str(n)
        for n in list(ipaddress.collapse_addresses(v4)) + list(ipaddress.collapse_addresses(v6))
    )


def address_count(cidr):
    return ipaddress.ip_network(str(cidr), strict=False).num_addresses


def network_contains(cidr, ip):
    return ipaddress.ip_address(str(ip)) in ipaddress.ip_network(str(cidr), strict=False)


class _TrieNode:
    __slots__ = ("children", "value")

    def __init__(self):
        self.children = {}
        self.value = None


class RadixLookup:
    """Longest-prefix lookup over a binary trie per address family."""

    def __init__(self):
        self._tries = {4: _TrieNode(), 6: _TrieNode()}

    @staticmethod
    def _bits(ip, version):
        value = int(ip)
        total = 32 if version == 4 else 128
        return [(value >> (total - 1 - i)) & 1 for i in range(total)]

    def insert(self, cidr, value):
        network = ipaddress.ip_network(str(cidr), strict=False)
        node = self._tries[network.version]
        for bit in self._bits(network.network_address, network.version)[: network.prefixlen]:
            node = node.children.setdefault(bit, _TrieNode())
        node.value = value

    def lookup(self, ip):
        address = ipaddress.ip_address(str(ip))
        node = self._tries[address.version]
        best = node.value
        for bit in self._bits(address, address.version):
            node = node.children.get(bit)
            if node is None:
                break
            if node.value is not None:
                best = node.value
        return best

    def __contains__(self, ip):
        return self.lookup(ip) is not None

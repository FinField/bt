"""Deterministic asset-registry and release-gate policy for FinField BT."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass


def _hash(value: object) -> str:
    return "sha256:" + hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


@dataclass(frozen=True)
class TokenListing:
    chain: str
    contract: str
    symbol: str
    decimals: int
    active: bool = True

    def __post_init__(self) -> None:
        if not all(isinstance(value, str) and value.strip() for value in (self.chain, self.contract, self.symbol)):
            raise ValueError("token chain, contract and symbol are required")
        if isinstance(self.decimals, bool) or not isinstance(self.decimals, int) or not 0 <= self.decimals <= 255:
            raise ValueError("token decimals must be an integer from 0 to 255")

    @property
    def asset_id(self) -> str:
        return f"{self.chain.lower()}:{self.contract.lower()}"

    def to_record(self) -> dict[str, object]:
        return {"active": self.active, "chain": self.chain.lower(), "contract": self.contract.lower(),
                "decimals": self.decimals, "symbol": self.symbol.upper()}


@dataclass(frozen=True)
class TokenRegistry:
    listings: tuple[TokenListing, ...]

    def __post_init__(self) -> None:
        if not self.listings:
            raise ValueError("token registry requires at least one listing")
        ids = [listing.asset_id for listing in self.listings]
        if len(ids) != len(set(ids)):
            raise ValueError("token registry cannot contain duplicate chain/contract listings")

    @property
    def root(self) -> str:
        return _hash({"kind": "finfield.bt.token-registry.v1", "listings": [listing.to_record() for listing in sorted(self.listings, key=lambda item: item.asset_id)]})

    def active(self, asset_id: str) -> TokenListing | None:
        for listing in self.listings:
            if listing.asset_id == asset_id.lower() and listing.active:
                return listing
        return None


@dataclass(frozen=True)
class MarketRelease:
    registry_root: str
    base_asset: str
    quote_asset: str
    audit_reference: str
    finality_confirmations: int
    gither_root: str

    def __post_init__(self) -> None:
        if not self.registry_root.startswith("sha256:") or len(self.registry_root) != 71:
            raise ValueError("registry root must be a sha256 digest")
        if self.base_asset.lower() == self.quote_asset.lower():
            raise ValueError("base and quote assets must differ")
        if not self.audit_reference or not self.gither_root:
            raise ValueError("audit and Gither references are required")
        if isinstance(self.finality_confirmations, bool) or not isinstance(self.finality_confirmations, int) or self.finality_confirmations <= 0:
            raise ValueError("finality confirmations must be positive")


def release_ready(registry: TokenRegistry, release: MarketRelease) -> bool:
    """Accept a policy release only when reviewed active assets and roots agree."""
    return bool(release.registry_root == registry.root and registry.active(release.base_asset) and registry.active(release.quote_asset))

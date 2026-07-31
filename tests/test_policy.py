from __future__ import annotations

import pytest

from finfield_bt import MarketRelease, TokenListing, TokenRegistry, release_ready


def _registry() -> TokenRegistry:
    return TokenRegistry((TokenListing("base", "0xbase", "BASE", 18), TokenListing("base", "0xquote", "USDC", 6)))


def test_registry_root_is_stable_and_release_requires_active_reviewed_assets():
    registry = _registry()
    assert registry.root == _registry().root
    release = MarketRelease(registry.root, "base:0xbase", "base:0xquote", "audit:independent", 12, "sha256:" + "1" * 64)
    assert release_ready(registry, release)
    assert not release_ready(registry, MarketRelease("sha256:" + "2" * 64, "base:0xbase", "base:0xquote", "audit:independent", 12, "sha256:" + "1" * 64))


def test_registry_rejects_duplicates_and_release_rejects_same_asset():
    with pytest.raises(ValueError, match="duplicate"):
        TokenRegistry((TokenListing("base", "0x1", "ONE", 18), TokenListing("BASE", "0X1", "ONE", 18)))
    with pytest.raises(ValueError, match="differ"):
        MarketRelease("sha256:" + "1" * 64, "base:0x1", "base:0x1", "audit:1", 1, "root:1")

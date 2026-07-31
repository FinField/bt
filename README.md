# FinField BT

FinField BT is the token-policy and release-evidence module of the Knitweb
ecosystem. It is deliberately distinct from [`Knitweb/bt`](https://github.com/Knitweb/bt),
which owns Bluetooth short-range transport and local discovery.

This package is dependency-free and defines only deterministic data contracts:

- reviewed token listings and a reproducible registry root;
- a market-release policy bound to that registry root;
- audit, finality and Gither-root evidence checks.

It does **not** custody keys, broadcast transactions, match orders, offer an
exchange, bridge PLS to Base or determine a token price. Vank and deployment
adapters own any actual chain interaction.

## Usage

```python
from finfield_bt import MarketRelease, TokenListing, TokenRegistry, release_ready

registry = TokenRegistry((
    TokenListing("base", "0xbase", "BASE", 18),
    TokenListing("base", "0xquote", "USDC", 6),
))
release = MarketRelease(
    registry_root=registry.root,
    base_asset="base:0xbase",
    quote_asset="base:0xquote",
    audit_reference="audit:independent",
    finality_confirmations=12,
    gither_root="sha256:" + "0" * 64,
)
assert release_ready(registry, release)
```

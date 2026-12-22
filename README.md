# doge.gay bridge: valid signatures for unlimited mints (20 to 22 December 2026)

The contract's own approved minter signed for more DOGE than exists, again and again. An independent review from public data, with a read-only script that reproduces the on-chain evidence.

| | |
|---|---|
| What happened | Signatures from the approved minter created 10²⁴ DOGE on each of two chains, and far more over the next two days |
| Loss | About $4.9 million (reported) |
| Root cause | A signing key or signing service was compromised, and the contract sets no limit on a mint |
| Still open | When checked on 22 December, both contracts still accepted that minter |

- **[REPORT.md](REPORT.md)**: the full report, with timeline, evidence, root cause, findings and recommendations.
- **[evidence/](evidence/)**: the script's output (`evidence.json`, `run.log`).
- **[scripts/](scripts/)**: the script.

## Reproduce

Python 3.8 or later, standard library only. It takes about a minute.

```bash
python3 scripts/collect.py
```

The script only sends read requests to Ethereum and BNB Smart Chain public nodes. It signs and sends no transaction. Balances and other live values change over time, and free public nodes sometimes limit requests; if that happens, run it again.

## Notes

- **Users:** the supply is no longer backed. Do not treat this token as DOGE.
- Times are UTC. The report marks which facts were measured on-chain and which were only reported by others.
- No claim is made about the identity of any person behind any address.

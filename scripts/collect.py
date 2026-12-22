"""doge.gay: decode every mint listed below, recover its signer, reconcile supply."""
from common import *

TOKEN = "0x4206931337dc273a630d328da6441786bfad668f"
MINTS = [("eth", h) for h in (
    "0x6c83933ae749819110a34be2045e18d81b2d919de7da3c63f7ddfb7827a62b56",
    "0x2529802aab6c19127a45d7ffade0e064e192d8c0133cd6e5f92d7ff46c10867d",
    "0x1340a8e2dd44e23eb0d72a7edf7484151512b546ab1711e8db85b1687998338f",
    "0x16b0dd095d316e6dae151240d45c6225cb2b820e214328a2e04ed4495dd4bb17",
    "0x52bee3b75cdd8c32f67b4a677462bcadfad3e1bfa1bc936faf0092cd6f75d8f1",
    "0x0cb9127e2496446b8d6af695cbb572d4416e4c3b821af638baf2d566963b4fb7",
    "0x7149c01ae10ab3a1e52b0345118465e8ce16c725bf9264e3a0bbddf7f783f6fd",
    "0x48a2c6676848125592587cf8ce460d5da17aff2749be4541f6acd07e7b480591",
    "0xd5bab1d6e5f12f119b0c3e8414d0e2788b7eb0a0df571396b2b1a74b19d17ef9",
    "0xe463629105a9d7092c1d2ce0095ff00eb44a568a4ea549280cc66d699ed225a3",
    "0x5b8232c5b44b0db4b28598f0ac1a00d19d6b649eed34bee349e6c24c9ec53cb6",
    "0x047d1ab93ae0c0dc7d4938540115f9e6f11f0f12baab5cb2c1846210c6e57cc1")]
MINTS.append(("bsc", "0x35f67e995a7a56cbf01cd59436f43ac6c84b9a300c8427ed3bddf919d1123870"))
TYPEHASH = keccak(b"JoinParty(address to,uint256 amount,uint256 instructionId)")
JOIN = selector("joinParty(address,uint256,uint256,uint8,bytes32,bytes32)")
BATCH = "0xce277ece"  # batch form: (amount, instructionId, to, v, r, s)[]
DOMAIN = {c: bytes.fromhex(call(c, TOKEN, selector("DOMAIN_SEPARATOR()"))[2:]) for c in ("eth", "bsc")}


def decode(item):
    chain, h = item
    t = tx(chain, h)
    n = int(t["blockNumber"], 16)
    row = {"chain": chain, "tx": h, "block": n, "time": block_time(chain, n), "sender": t["from"],
           "selector": t["input"][:10]}
    if t["input"][:10] in (JOIN, BATCH):
        w = words(t["input"][10:])
        if t["input"][:10] == BATCH:  # one entry: reorder it to match joinParty
            e = w[2:]
            w = [e[2], e[0], e[1]] + e[3:6]
        digest = keccak(b"\x19\x01" + DOMAIN[chain] + keccak(TYPEHASH + bytes.fromhex(w[0] + w[1] + w[2])))
        row.update(to=addr(w[0]), amount_doge=int(w[1], 16) / 1e8, amount_raw=str(int(w[1], 16)),
                   instruction_id=str(int(w[2], 16)), signer=ecrecover(chain, digest, int(w[3], 16), w[4], w[5]))
    return row


rows = pmap(decode, MINTS)
for r in rows:
    print(r["chain"], r["time"], r.get("instruction_id"), "to", r.get("to"), r.get("amount_doge"), "signer", r.get("signer"))
state = {}
for c in ("eth", "bsc"):
    signers = {r["signer"] for r in rows if r.get("signer")}
    state[c] = {"total_supply_doge": int(call(c, TOKEN, "0x18160ddd"), 16) / 1e8, "owner": addr(call(c, TOKEN, "0x8da5cb5b")),
                "minters": {s: bool(int(call(c, TOKEN, selector("minters(address)") + pad(s)), 16)) for s in signers}}
    print(c, state[c])
ATTACKER = "0xd903ecf8f49e7b04f7af4890040b6553ee328580"
balances = {c: int(rpc(c, "eth_getBalance", [ATTACKER, "latest"]), 16) / 1e18 for c in ("eth", "bsc")}
print("first attacker's native balance now", balances)
decoded = sum(int(r["amount_raw"]) for r in rows if r["chain"] == "eth" and "amount_raw" in r) / 1e8
print("sum of decoded Ethereum mints", decoded)
save("evidence.json", {"checked": utc(time.time()), "mints": rows, "state": state, "first_attacker_native_balance": balances, "eth_mints_sum_doge": decoded})

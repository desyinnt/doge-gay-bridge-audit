# doge.gay bridge: valid signatures for unlimited mints (20 to 22 December 2026)

Independent review from public data. Times are UTC. "Measured" means read from the chain by the script in this repository; "reported" means taken from a source in section 9.

## 1. Summary

doge.gay issues a DOGE token on Ethereum and BNB Smart Chain, backed by DOGE held on Dogecoin. New tokens need a signature from an approved minter. On 20 December 2026 someone presented signatures for **one septillion DOGE (10²⁴) on each chain**, sold part of the tokens, and redeemed some for real DOGE.

We recomputed the signed message for each mint and recovered the signer. **Every one was signed by the contract's own approved minter**, `0x420693133795e8a8022691a047585afbeff4127d`. The contract was not tricked; the signing key or the service behind it was.

**The signing did not stop there.** The same minter's signature was used for more unbacked mints about four to five hours later, and again on 22 December. When we checked, both contracts still accepted that minter.

| | |
|---|---|
| Severity | Critical |
| Loss | About $4.9 million (reported) |
| Class | Signing key or signing service compromise; no mint limit |
| Token (both chains) | `0x4206931337dc273a630d328da6441786bfad668f` |
| First attacker | `0xd903ecf8f49e7b04f7af4890040b6553ee328580` |

> **For users:** the supply of this token is no longer backed. Do not buy it or treat it as DOGE unless the project announces a migration.

## 2. Mints

All measured, all signed by the same minter.

| Time | Chain | Instruction | Amount (DOGE) | Recipient |
|---|---|---|---:|---|
| 12-20 14:50:59 | Ethereum | 20990 | 10²⁴ | `0xd903…8580` |
| 12-20 14:51:05 | BNB Chain | 20991 | 10²⁴ | `0xd903…8580` |
| 12-20 15:23:11 | Ethereum | 20936 | 885,603,459.30 | `0x7f48…4e06` (see below) |
| 12-20 19:05:23 | Ethereum | 20991 | 10¹⁴ | `0x2029…7371` |
| 12-20 19:47:35 to 19:56:11 | Ethereum | 20992 to 20996 | 5 × 10²⁴ | `0xe87b…8247` |
| 12-20 20:27:59 | Ethereum | 20997 | 1,000 | `0xbfd0…140b` |
| 12-22 04:23:59 | Ethereum | random-looking number | 10¹⁷ | `0xfb9e…2e98` |
| 12-22 04:29:59 | Ethereum | random-looking number | 10²⁵ | `0xfb9e…2e98` |
| 12-22 04:32:47 | Ethereum | random-looking number | 10²⁶ | `0xfb9e…2e98` |

These Ethereum mints add up to 1.16 × 10²⁶ DOGE, which matches the token's total supply on Ethereum to within rounding. Supply on BNB Chain was 1.03 × 10²⁶, which means large mints took place there too. We decoded only the first of them, because public BNB Chain nodes do not serve the event history.

**Instruction 20936 is unexplained.** It has a lower number than the first attack and used the batch function, so it may be an ordinary bridge transfer. But 885 million DOGE is far more than the reserves the bridge is reported to have had. We do not count it either way.

Three different recipients used signatures at three different times. That may be one person with several wallets, or several people with access to the signer. We cannot tell which.

## 3. Root cause

The mint function in the verified source:

```solidity
bytes32 hash = getSigningHash(keccak256(abi.encode(joinPartyTypeHash, _to, _amount, _instructionId)));
address signer = ecrecover(hash, _v, _r, _s);
require(minters[signer], "Not signed by a minter");
mintCore(_to, _amount);
```

It checks that the instruction is unused and that the signer is approved. It does **not** limit the amount, require a second signer, check reserves or slow down large mints. The contract has no pause function. One leaked key, or one signing service that can be persuaded to sign, is enough to create any amount.

The minter address had never sent a transaction on either chain, which is normal for a key that only signs messages. How the signatures were obtained is **not publicly known**.

## 4. Findings

| # | Severity | Finding |
|---|---|---|
| 1 | Critical | A single signature authorised a mint of any size |
| 2 | Critical | The minter remained approved on both chains at least until 22 December, although the owner can remove it with `setMinter` |
| 3 | High | No supply cap. Real DOGE supply is about 1.5 × 10¹¹, so the first mint was trillions of times too large |
| 4 | High | No pause function |
| 5 | High | Redemptions for real DOGE were paid after the unbacked mint (reported) |

## 5. Where the money went

- Measured: when checked, the first attacker's wallet held **1,353.20 ETH** and **1,846.72 BNB**.
- Reported: one trillion tokens were sold for 1,846.66 BNB. Five redemptions of 20 million DOGE each were requested, and two were paid, worth about $2 million. About 8.8 million DOGE was left in the bridge's wallets.

## 6. Recommendations

**Now**

1. Call `setMinter` to remove the minter on both chains. Until then more tokens can be created.
2. Stop all redemptions on the Dogecoin side.
3. Ask exchanges and front ends to delist the token, and plan a new token from a snapshot taken before 14:50:59 on 20 December.

**For the next version**

4. Require several independent signers, with keys in hardware.
5. Cap each mint, and total supply, by the proven DOGE reserve.
6. Add a pause that a separate key can trigger.
7. Have the signer check the Dogecoin deposit independently before signing, and use sequential instruction numbers that the contract enforces.

## 7. Method

The script reads each mint transaction, rebuilds the EIP-712 hash from the contract's own `DOMAIN_SEPARATOR()`, and recovers the signer with the EVM's `ecrecover`. It then reads `minters`, total supply and owner from both chains.

## 8. Limits of this review

- The way the signatures were obtained is unknown.
- Later mints on BNB Chain were inferred from total supply, not listed one by one.
- The Dogecoin side was not examined; redemption figures are reported.
- No claim is made about who controls any address.

## 9. Sources

- The Block, <https://www.theblock.co/news/defi/2026-12-20-attacker-mints-two-septillion-fake-doge-on-doge-gay-bridge-walks-off-with-5-million-456245>
- TokenPost, <https://www.tokenpost.com/news/technology/79203> and <https://www.tokenpost.com/news/technology/80064>
- DefiLlama hacks list, <https://defillama.com/hacks>
- Contract source from Sourcify; Ethereum and BNB Smart Chain public nodes

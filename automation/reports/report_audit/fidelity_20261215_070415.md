# Report audit - strategy fidelity

Whether each detector implements the SOP it is documented against.

**0 red** - 1 amber - 0 ok

red = the recomputed value disagrees with the reported value.
amber = a number with no data file to check it against.

## Amber - cannot be verified

| Family | Subject | Check | Expected | Reported |
|---|---|---|---|---|
| strategy_fidelity | Argon Gold (argon-gold) | implements the SOP | a judgement | unverifiable |

- **Argon Gold (argon-gold)** - HTTP 429: {"type":"error","error":{"type":"rate_limit_error","message":"Token Plan usage limit reached: Upgrade your Token Plan or purchase Credits for more usage. (2056)","http_code":"429"},"request_id":"076fa8effa58768b422872f492b14fd8"}


# Report audit - strategy fidelity

Whether each detector implements the SOP it is documented against.

**0 red** - 1 amber - 0 ok

red = the recomputed value disagrees with the reported value.
amber = a number with no data file to check it against.

## Amber - cannot be verified

| Family | Subject | Check | Expected | Reported |
|---|---|---|---|---|
| strategy_fidelity | Argon Gold (argon-gold) | implements the SOP | a judgement | unverifiable |

- **Argon Gold (argon-gold)** - HTTP 402: {"type":"error","error":{"type":"insufficient_balance_error","message":"The Token Plan usage limit has been reached. To avoid interruption, please upgrade your plan or buy credits and turn on auto consumption. (2067)","http_code":"402"},"request_id":"0768db61ba6072123ea1376318a53a72"}


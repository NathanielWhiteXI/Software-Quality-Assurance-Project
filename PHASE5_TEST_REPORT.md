# Phase 5 Test Report

## Methods selected for white-box testing

### 1. `backend.transfer()`
Coverage target: **statement coverage**

Covered scenarios:
- valid transfer updates both balances and transaction counts
- missing destination account raises an error
- insufficient funds raises an error

### 2. `read.read_old_bank_accounts()`
Coverage target: **decision and loop coverage**

Covered scenarios:
- valid record lines are parsed correctly
- invalid line length is rejected
- incorrect spacing or non-digit account numbers are rejected
- invalid status values are rejected
- invalid balance fields are rejected
- invalid transaction counts are rejected
- valid accounts are sorted after the file is processed
- empty files return an empty list

## Test execution result
Command used:

```bash
pytest -q
```

Observed result at packaging time:

```text
5 passed
```

## Failures uncovered
No failures were observed in the included Phase 5 unit tests at the time this package was prepared.

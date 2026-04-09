# Banking System Design Document

## Overview
This project implements a simplified banking system using a **Front End / Back End** architecture. The front end validates and records transaction sessions as daily transaction files. The back end processes those files in batch mode and updates persistent account files. This separation is preserved in Phase 6 through Unix shell scripts that coordinate the two programs without shared in-memory state.

## High-level architecture
### Front End responsibilities
- Reads the current accounts file.
- Accepts user session input.
- Validates transaction requests according to session rules.
- Writes a daily transaction file for each session.

### Back End responsibilities
- Reads the merged daily transaction file.
- Reads the current and master account files.
- Applies valid transactions in batch order.
- Writes updated current and master account files.

### Script responsibilities
- `daily.sh` runs multiple front-end sessions, saves separate transaction files, merges them, and runs the back end once.
- `weekly.sh` runs the daily workflow seven times, using the previous day’s current accounts output as the next day’s input.

## Inputs and outputs
### Input files
- Current Bank Accounts File
- Master Bank Accounts File
- Front-end session text files

### Intermediate files
- One Daily Bank Account Transaction File per front-end session
- One Merged Daily Bank Account Transaction File per day

### Output files
- Updated Current Bank Accounts File
- Updated Master Bank Accounts File

## Main components
| Component | Intention |
|---|---|
| `frontend.Account` | Represents an account loaded into the front-end session state. |
| `frontend.py` | Validates user actions and records transactions in the front-end transaction-file format. |
| `main.py` | Runs the interactive or redirected front-end command loop. |
| `backend.py` | Provides back-end account operations used by the Phase 5 unit tests. |
| `backend_main.Account` | Represents an account record used by the batch-processing back end. |
| `backend_main.py` | Processes merged transaction files and writes updated account files. |
| `read.py` | Parses and validates the master accounts file format. |
| `write.py` | Writes account records back to the fixed-width output format. |
| `scripts/daily.sh` | Automates a single day of integrated banking-system operation. |
| `scripts/weekly.sh` | Automates seven consecutive daily runs for a weekly simulation. |

## Method summary
| Module | Method | Intention |
|---|---|---|
| `main.py` | `_inp` | Reads one line of input in either interactive or test mode. |
| `main.py` | `main` | Runs the front-end menu loop and dispatches each selected command. |
| `frontend.py` | `reset_runtime_state` | Clears the current session state and reloads current accounts from file. |
| `frontend.py` | `format_alpha` | Formats an alphabetic field to a fixed-width text-file field. |
| `frontend.py` | `format_numeric` | Formats a numeric field to a fixed-width zero-padded field. |
| `frontend.py` | `format_money` | Formats a balance or amount as an eight-character monetary field. |
| `frontend.py` | `load_current_accounts` | Reads the current accounts file into front-end runtime objects. |
| `frontend.py` | `write_transaction_file` | Writes the recorded transaction lines for one session to disk. |
| `frontend.py` | `get_account_by_number` | Looks up an account in the front-end session cache by account number. |
| `frontend.py` | `account_belongs_to_holder` | Checks whether an account belongs to a named holder. |
| `frontend.py` | `lowest_unused_account_id` | Finds the lowest available account number for account creation. |
| `frontend.py` | `display_main_menu` | Reads the next menu command based on the current session mode. |
| `frontend.py` | `record_transaction` | Formats and stores one transaction in the front-end output format. |
| `frontend.py` | `handle_login` | Starts an admin or standard session after validating the login request. |
| `frontend.py` | `handle_logout` | Ends the current session and writes the session transaction file. |
| `frontend.py` | `require_login` | Reports whether a session is currently active. |
| `frontend.py` | `_require_active_account` | Returns an active account only if it exists and matches any required holder. |
| `frontend.py` | `handle_create_account` | Records an account-creation transaction for an admin session. |
| `frontend.py` | `handle_deposit` | Records a deposit transaction for an active account. |
| `frontend.py` | `handle_withdraw` | Records a withdrawal transaction after front-end rule checks. |
| `frontend.py` | `handle_transfer` | Records a transfer transaction after validating both accounts and the amount. |
| `frontend.py` | `handle_paybill` | Records a bill-payment transaction after validating company and amount rules. |
| `frontend.py` | `handle_view_account` | Placeholder handler for a view-account command. |
| `frontend.py` | `handle_list_accounts` | Placeholder handler for a list-accounts command. |
| `frontend.py` | `handle_delete_account` | Records an account-deletion transaction for an admin session. |
| `frontend.py` | `handle_disable_account` | Records an account-disable transaction for an admin session. |
| `frontend.py` | `handle_change_plan` | Records an account-plan-change transaction for an admin session. |
| `backend.py` | `load_accounts` | Loads the master accounts file for back-end operations. |
| `backend.py` | `save_accounts` | Saves a modified account collection back to disk. |
| `backend.py` | `find_account` | Finds an account record by number in a list of accounts. |
| `backend.py` | `verify_account_owner` | Verifies that an account belongs to a named user. |
| `backend.py` | `create_account` | Creates a new account record and saves it. |
| `backend.py` | `deposit` | Adds funds to an active account and saves the result. |
| `backend.py` | `withdraw` | Removes funds from an active account if enough balance exists. |
| `backend.py` | `transfer` | Moves funds from one active account to another. |
| `backend.py` | `pay_bill` | Deducts a bill payment from a valid account owned by the given user. |
| `backend.py` | `delete_account` | Deletes an account after verifying ownership. |
| `backend.py` | `disable_account` | Disables an account after verifying ownership. |
| `backend.py` | `change_plan` | Toggles the account plan after verifying ownership. |
| `backend.py` | `get_account` | Returns one account record by account number. |
| `backend.py` | `get_all_accounts` | Returns all saved account records. |
| `backend_main.py` | `parse_current_accounts` | Parses the current accounts file into batch-processing account objects. |
| `backend_main.py` | `parse_master_accounts` | Parses the master accounts file into batch-processing account objects. |
| `backend_main.py` | `write_current_accounts` | Writes the updated current accounts file after a batch run. |
| `backend_main.py` | `write_master_accounts` | Writes the updated master accounts file after a batch run. |
| `backend_main.py` | `next_id` | Finds the next available account number during batch account creation. |
| `backend_main.py` | `apply_transactions` | Applies all transactions in a merged daily transaction file. |
| `read.py` | `read_old_bank_accounts` | Validates and parses fixed-width master account records. |
| `write.py` | `write_new_current_accounts` | Writes fixed-width account records in sorted order. |

## Data flow
```text
Session input files
    -> Front End (main.py + frontend.py)
    -> Separate daily transaction files
    -> daily.sh merge step
    -> Merged daily transaction file
    -> Back End (backend_main.py)
    -> Updated current/master account files
```

## Phase 5 test focus
The white-box unit tests target:
- `backend.transfer()` for statement coverage.
- `read.read_old_bank_accounts()` for decision and loop coverage.

## Phase 6 integration summary
The integration layer satisfies the Phase 6 requirement that the front end and back end be invoked separately and communicate only through text files. The daily script runs multiple front-end sessions and merges the generated files. The weekly script repeats that process for seven days and carries the current accounts output forward from one day to the next.

import os
from dataclasses import dataclass
from typing import Dict, List, Optional

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_ACCOUNTS_FILE = os.environ.get("CURRENT_ACCOUNTS_FILE", os.path.join(BASE_DIR, "..", "tests", "current_accounts", "currentaccounts.txt"))
DEFAULT_TRANSACTION_FILE = os.environ.get("TRANSACTION_OUTPUT_FILE", os.path.join(BASE_DIR, "..", "records", "bank_transaction_file.txt"))
VALID_COMPANIES = {"EC", "CQ", "FI"}

@dataclass
class Account:
    account_number: str
    name: str
    status: str
    balance: float
    plan: str = "NP"

current_session = {"logged_in": False, "mode": None, "account_holder": None}
session_bill_totals = {"EC": 0.0, "CQ": 0.0, "FI": 0.0}
session_transactions: List[str] = []
session_accounts: Dict[str, Account] = {}
transaction_output_path = DEFAULT_TRANSACTION_FILE

def reset_runtime_state() -> None:
    global current_session, session_bill_totals, session_transactions, session_accounts
    current_session = {"logged_in": False, "mode": None, "account_holder": None}
    session_bill_totals = {"EC": 0.0, "CQ": 0.0, "FI": 0.0}
    session_transactions = []
    session_accounts = load_current_accounts(DEFAULT_ACCOUNTS_FILE)

def format_alpha(field: str, length: int) -> str: return str(field).ljust(length)[:length]
def format_numeric(field: str, length: int) -> str: return str(field).strip().zfill(length)[-length:]
def format_money(amount: float) -> str: return f"{float(amount):08.2f}"

def load_current_accounts(file_path: str) -> Dict[str, Account]:
    accounts = {}
    if not os.path.exists(file_path): return accounts
    with open(file_path, 'r', encoding='utf-8') as fh:
        for raw in fh:
            line = raw.rstrip('\n')
            if not line or line.startswith('!0000'): continue
            accounts[line[0:5]] = Account(line[0:5], line[6:26].rstrip(), line[27], float(line[29:37]))
    return accounts

def write_transaction_file(file_path: str, lines: List[str]) -> None:
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    with open(file_path, 'w', encoding='utf-8') as fh:
        for line in lines: fh.write(line + '\n')

def get_account_by_number(account_number: str) -> Optional[Account]: return session_accounts.get(format_numeric(account_number,5))
def account_belongs_to_holder(account_number: str, holder: str) -> bool:
    a = get_account_by_number(account_number); return a is not None and a.name == holder

def lowest_unused_account_id() -> str:
    used = {int(k) for k in session_accounts.keys()}; x=0
    while x in used: x += 1
    return f"{x:05d}"

def display_main_menu(test_mode=False):
    if not current_session['logged_in']:
        while True:
            try: choice = input() if test_mode else input('Select an option: ')
            except EOFError: return 2,'a'
            try: return int(choice),'a'
            except ValueError: pass
    if current_session['mode']=='standard':
        while True:
            try: choice = input() if test_mode else input('Select an option: ')
            except EOFError: return 2,'b'
            try: return int(choice),'b'
            except ValueError: pass
    while True:
        try: choice = input() if test_mode else input('Select an option: ')
        except EOFError: return 2,'c'
        try: return int(choice),'c'
        except ValueError: pass

def record_transaction(code: str, account_holder: str = '', account_number: str = '00000', amount: float = 0.0, misc: str = ''):
    line = f"{format_numeric(code,2)} {format_alpha(account_holder,20)} {format_numeric(account_number,5)} {format_money(amount)}{format_alpha(misc,2)}"
    print(line)
    session_transactions.append(line)

def handle_login(session_type: str, account_holder: Optional[str] = None):
    if current_session['logged_in']: return 'Error: Already logged in.'
    if session_type not in {'standard','admin'}: return 'Error: Invalid session type.'
    if session_type == 'standard' and not account_holder: return 'Error: Standard login requires account holder name.'
    current_session.update({'logged_in': True, 'mode': session_type, 'account_holder': account_holder})
    return 'ok'

def handle_logout():
    if not current_session['logged_in']: return 'Error: No active session.'
    record_transaction('00')
    write_transaction_file(transaction_output_path, session_transactions)
    current_session.update({'logged_in': False, 'mode': None, 'account_holder': None})
    session_bill_totals.update({'EC':0.0,'CQ':0.0,'FI':0.0})
    return 'ok'

def require_login() -> bool: return current_session['logged_in']
def _require_active_account(account_number: str, holder: Optional[str] = None) -> Optional[Account]:
    acc = get_account_by_number(account_number)
    if acc is None or acc.status != 'A': return None
    if holder is not None and acc.name != holder: return None
    return acc

def handle_create_account(name: str, initial_balance: float):
    if current_session['mode'] != 'admin': return 'Error: Privileged Transaction.'
    new_id = lowest_unused_account_id(); session_accounts[new_id] = Account(new_id, name, 'A', float(initial_balance)); record_transaction('05', name, new_id, initial_balance); return 'ok'

def handle_deposit(account_id: str, amount: float):
    acc = get_account_by_number(account_id)
    if acc is None or acc.status != 'A': return 'Error: Account does not exist.'
    record_transaction('04', acc.name, account_id, amount); return 'ok'

def handle_withdraw(account_id: str, amount: float, account_owner: Optional[str]=None):
    if amount > 500: return 'Error: over 500.'
    owner = account_owner if account_owner is not None else current_session['account_holder']
    acc = _require_active_account(account_id, owner)
    if acc is None: return 'Error: Account does not exist.'
    if amount > acc.balance: return 'Error: Cannot overdraft.'
    record_transaction('01', owner or '', account_id, amount); return 'ok'

def handle_transfer(src_id: str, dest_id: str, amount: float):
    src = _require_active_account(src_id, current_session['account_holder']); dst = _require_active_account(dest_id)
    if src is None: return 'Error: wrong source.'
    if dst is None: return 'Error: bad dest.'
    if amount > 1000: return 'Error: over 1000.'
    if amount > src.balance: return 'Error: overdraft.'
    record_transaction('02', current_session['account_holder'] or '', src_id, amount, format_numeric(dest_id,2)); return 'ok'

def handle_paybill(account_number: str, company_code: str, amount: float, account_holder: Optional[str]=None):
    if company_code not in VALID_COMPANIES: return 'Error: Invalid company.'
    if amount <= 0 or amount > 2000: return 'Error: Invalid payment amount.'
    holder = account_holder if current_session['mode']=='admin' else current_session['account_holder']
    acc = _require_active_account(account_number, holder)
    if acc is None or amount > acc.balance: return 'Error: Account does not exist.'
    if current_session['mode']=='standard' and session_bill_totals[company_code] + amount > 2000: return 'Error: limit.'
    record_transaction('03', holder or '', account_number, amount, company_code)
    if current_session['mode']=='standard': session_bill_totals[company_code] += amount
    return 'ok'

def handle_view_account(account_id: str): return 'ok'
def handle_list_accounts(): return 'ok'
def handle_delete_account(account_holder: str, account_number: str):
    if current_session['mode'] != 'admin': return 'Error: admin only.'
    acc = _require_active_account(account_number, account_holder)
    if acc is None: return 'Error: Account does not exist.'
    del session_accounts[format_numeric(account_number,5)]; record_transaction('06', account_holder, account_number); return 'ok'

def handle_disable_account(account_holder: str, account_number: str):
    if current_session['mode'] != 'admin': return 'Error: admin only.'
    acc = _require_active_account(account_number, account_holder)
    if acc is None: return 'Error: Account does not exist.'
    acc.status = 'D'; record_transaction('07', account_holder, account_number); return 'ok'

def handle_change_plan(account_holder: str, account_number: str):
    if current_session['mode'] != 'admin': return 'Error: admin only.'
    acc = _require_active_account(account_number, account_holder)
    if acc is None: return 'Error: Account does not exist.'
    acc.plan = 'SP' if acc.plan == 'NP' else 'NP'; record_transaction('08', account_holder, account_number); return 'ok'
reset_runtime_state()

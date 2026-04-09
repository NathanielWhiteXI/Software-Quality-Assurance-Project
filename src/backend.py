import os
from copy import deepcopy
from typing import List, Optional
from read import read_old_bank_accounts
from write import write_new_current_accounts
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ACCOUNTS_FILE = os.path.join(BASE_DIR, '..', 'tests', 'current_accounts', 'masteraccounts.txt')

def load_accounts() -> List[dict]:
    accounts = read_old_bank_accounts(ACCOUNTS_FILE)
    for acc in accounts: acc.setdefault('plan', 'NP')
    return accounts

def save_accounts(accounts: List[dict]) -> None:
    write_new_current_accounts(sorted([deepcopy(a) for a in accounts], key=lambda x: int(x['account_number'])), ACCOUNTS_FILE)

def find_account(accounts: List[dict], account_number: str) -> Optional[dict]:
    normalized = str(account_number).strip().zfill(5)
    for acc in accounts:
        if acc['account_number'] == normalized: return acc
    return None

def verify_account_owner(account: dict, name: str) -> bool: return account['name'] == name

def create_account(name: str, initial_balance: float) -> str:
    accounts = load_accounts(); used = {int(a['account_number']) for a in accounts}; n=0
    while n in used: n += 1
    new = {'account_number': f'{n:05d}', 'name': name, 'status':'A', 'balance': float(initial_balance), 'total_transactions':0, 'plan':'NP'}
    accounts.append(new); save_accounts(accounts); return new['account_number']

def deposit(account_number: str, amount: float) -> None:
    accounts = load_accounts(); acc = find_account(accounts, account_number)
    if not acc: raise Exception('Account not found')
    if acc['status'] != 'A': raise Exception('Account disabled')
    acc['balance'] += float(amount); acc['total_transactions'] += 1; save_accounts(accounts)

def withdraw(account_number: str, amount: float) -> None:
    accounts = load_accounts(); acc = find_account(accounts, account_number)
    if not acc: raise Exception('Account not found')
    if acc['status'] != 'A': raise Exception('Account disabled')
    if acc['balance'] < amount: raise Exception('Insufficient funds')
    acc['balance'] -= float(amount); acc['total_transactions'] += 1; save_accounts(accounts)

def transfer(src_account: str, dest_account: str, amount: float) -> None:
    accounts = load_accounts(); src = find_account(accounts, src_account); dst = find_account(accounts, dest_account)
    if not src or not dst: raise Exception('Account not found')
    if src['status'] != 'A' or dst['status'] != 'A': raise Exception('Account disabled')
    if src['balance'] < amount: raise Exception('Insufficient funds')
    src['balance'] -= float(amount); dst['balance'] += float(amount); src['total_transactions'] += 1; dst['total_transactions'] += 1; save_accounts(accounts)

def pay_bill(account_holder: str, account_number: str, company: str, amount: float) -> None:
    accounts = load_accounts(); acc = find_account(accounts, account_number)
    if not acc: raise Exception('Account not found')
    if acc['status'] != 'A': raise Exception('Account disabled')
    if not verify_account_owner(acc, account_holder): raise Exception('Account does not belong to user')
    if acc['balance'] < amount: raise Exception('Insufficient funds')
    acc['balance'] -= float(amount); acc['total_transactions'] += 1; save_accounts(accounts)

def delete_account(account_holder: str, account_number: str) -> None:
    accounts = load_accounts(); acc = find_account(accounts, account_number)
    if not acc: raise Exception('Account not found')
    if not verify_account_owner(acc, account_holder): raise Exception('Owner mismatch')
    accounts.remove(acc); save_accounts(accounts)

def disable_account(account_holder: str, account_number: str) -> None:
    accounts = load_accounts(); acc = find_account(accounts, account_number)
    if not acc: raise Exception('Account not found')
    if not verify_account_owner(acc, account_holder): raise Exception('Owner mismatch')
    acc['status'] = 'D'; save_accounts(accounts)

def change_plan(account_holder: str, account_number: str) -> None:
    accounts = load_accounts(); acc = find_account(accounts, account_number)
    if not acc: raise Exception('Account not found')
    if not verify_account_owner(acc, account_holder): raise Exception('Owner mismatch')
    acc['plan'] = 'SP' if acc.get('plan','NP') == 'NP' else 'NP'; save_accounts(accounts)

def get_account(account_number: str) -> dict:
    acc = find_account(load_accounts(), account_number)
    if not acc: raise Exception('Account not found')
    return acc

def get_all_accounts() -> List[dict]: return load_accounts()

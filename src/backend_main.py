import argparse, os
from dataclasses import dataclass
from typing import Dict
@dataclass
class Account:
    account_number: str; name: str; status: str; balance: float; total_transactions: int = 0; plan: str = 'NP'

def parse_current_accounts(path: str) -> Dict[str, Account]:
    accounts = {}
    with open(path, 'r', encoding='utf-8') as fh:
        for raw in fh:
            line = raw.rstrip('\n')
            if not line or line.startswith('!0000'): continue
            accounts[line[0:5]] = Account(line[0:5], line[6:26].rstrip(), line[27], float(line[29:37]))
    return accounts

def parse_master_accounts(path: str) -> Dict[str, Account]:
    accounts = {}
    if not os.path.exists(path): return accounts
    with open(path,'r',encoding='utf-8') as fh:
        for raw in fh:
            line = raw.rstrip('\n')
            if not line: continue
            accounts[line[0:5]] = Account(line[0:5], line[6:26].rstrip(), line[27], float(line[29:37]), int(line[38:42]) if len(line)>=42 else 0)
    return accounts

def write_current_accounts(path: str, accounts: Dict[str, Account]):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path,'w',encoding='utf-8') as fh:
        for acc in sorted(accounts.values(), key=lambda x: int(x.account_number)):
            fh.write(f"{acc.account_number} {acc.name.ljust(20)[:20]} {acc.status} {acc.balance:08.2f}\n")
        fh.write('!0000 END_OF_FILE          0 00000000\n')

def write_master_accounts(path: str, accounts: Dict[str, Account]):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path,'w',encoding='utf-8') as fh:
        for acc in sorted(accounts.values(), key=lambda x: int(x.account_number)):
            fh.write(f"{acc.account_number} {acc.name.ljust(20)[:20]} {acc.status} {acc.balance:08.2f} {acc.total_transactions:04d}\n")

def next_id(accounts: Dict[str, Account]) -> str:
    used = {int(k) for k in accounts.keys()}; n=0
    while n in used: n += 1
    return f'{n:05d}'

def apply_transactions(current_accounts: Dict[str, Account], master_accounts: Dict[str, Account], tx_path: str):
    current = {k: Account(**vars(v)) for k,v in current_accounts.items()}
    master = {k: Account(**vars(v)) for k,v in master_accounts.items()}
    def get(acc_id):
        if acc_id not in master and acc_id in current: master[acc_id] = Account(**vars(current[acc_id]))
        if acc_id not in master: raise ValueError(f'Unknown account {acc_id}')
        return master[acc_id]
    with open(tx_path,'r',encoding='utf-8') as fh:
        for raw in fh:
            line = raw.rstrip('\n')
            if not line: continue
            code,name,acc_id,amount,misc = line[0:2], line[3:23].rstrip(), line[24:29], float(line[30:38]), line[38:40].rstrip()
            if code == '00': continue
            if code == '01':
                acc = get(acc_id)
                if acc.status == 'A': acc.balance -= amount; acc.total_transactions += 1
            elif code == '02':
                src = get(acc_id); dst = get('000'+misc)
                if src.status == dst.status == 'A': src.balance -= amount; dst.balance += amount; src.total_transactions += 1; dst.total_transactions += 1
            elif code == '03':
                acc = get(acc_id)
                if acc.status == 'A': acc.balance -= amount; acc.total_transactions += 1
            elif code == '04':
                acc = get(acc_id)
                if acc.status == 'A': acc.balance += amount; acc.total_transactions += 1
            elif code == '05':
                new_acc = Account(acc_id if acc_id not in master else next_id(master), name, 'A', amount, 0)
                master[new_acc.account_number] = new_acc
            elif code == '06': master.pop(acc_id, None)
            elif code == '07': get(acc_id).status = 'D'
            elif code == '08':
                acc = get(acc_id); acc.plan = 'SP' if acc.plan == 'NP' else 'NP'
    current.clear(); current.update({k: Account(v.account_number, v.name, v.status, v.balance, v.total_transactions, v.plan) for k,v in master.items()})
    current_accounts.clear(); current_accounts.update(current); master_accounts.clear(); master_accounts.update(master)
if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--transactions', required=True); p.add_argument('--current-in', required=True); p.add_argument('--master-in', required=True); p.add_argument('--current-out', required=True); p.add_argument('--master-out', required=True); a = p.parse_args()
    current = parse_current_accounts(a.current_in); master = parse_master_accounts(a.master_in)
    if not master: master = {k: Account(v.account_number, v.name, v.status, v.balance, 0, v.plan) for k,v in current.items()}
    apply_transactions(current, master, a.transactions); write_current_accounts(a.current_out, current); write_master_accounts(a.master_out, master)

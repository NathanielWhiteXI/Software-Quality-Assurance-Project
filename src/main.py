import sys
from frontend import *

def _inp(test_mode, prompt=''):
    try: return input() if test_mode else input(prompt)
    except EOFError: return None

def main(test_mode):
    while True:
        choice, front_end_mode = display_main_menu(test_mode)
        if choice == 1:
            session_type = _inp(test_mode)
            if session_type is None: break
            session_type = session_type.lower()
            if session_type == 'standard':
                name = _inp(test_mode)
                if name is None: break
                handle_login(session_type, name)
            elif session_type == 'admin':
                handle_login(session_type)
        elif choice == 2 and front_end_mode in ['b','c']:
            handle_logout()
        elif choice == 3 and front_end_mode in ['b','c']:
            if not require_login(): continue
            name = _inp(test_mode); balance = _inp(test_mode)
            if name is None or balance is None: break
            handle_create_account(name, float(balance))
        elif choice == 4 and front_end_mode in ['b','c']:
            if not require_login(): continue
            acc_id = _inp(test_mode); amount = _inp(test_mode)
            if acc_id is None or amount is None: break
            handle_deposit(acc_id, float(amount))
        elif choice == 5 and front_end_mode in ['b','c']:
            if not require_login(): continue
            if current_session['mode'] == 'standard':
                acc_id = _inp(test_mode); amount = _inp(test_mode)
                if acc_id is None or amount is None: break
                handle_withdraw(acc_id, float(amount))
            else:
                owner = _inp(test_mode); acc_id = _inp(test_mode); amount = _inp(test_mode)
                if owner is None or acc_id is None or amount is None: break
                handle_withdraw(acc_id, float(amount), owner)
        elif choice == 6 and front_end_mode in ['b','c']:
            if not require_login(): continue
            src = _inp(test_mode); dest = _inp(test_mode); amount = _inp(test_mode)
            if src is None or dest is None or amount is None: break
            handle_transfer(src, dest, float(amount))
        elif choice == 7 and front_end_mode in ['b','c']:
            if not require_login(): continue
            holder = _inp(test_mode) if current_session['mode']=='admin' else None
            acc_number = _inp(test_mode); company = _inp(test_mode); amount = _inp(test_mode)
            if acc_number is None or company is None or amount is None: break
            handle_paybill(acc_number, company.upper(), float(amount), holder)
        elif choice == 8 and front_end_mode in ['b','c']:
            if not require_login(): continue
            acc_id = _inp(test_mode)
            if acc_id is None: break
            handle_view_account(acc_id)
        elif choice == 9 and front_end_mode in ['b','c']:
            if not require_login(): continue
            handle_list_accounts()
        elif choice == 10 and front_end_mode == 'c':
            holder = _inp(test_mode); acc = _inp(test_mode)
            if holder is None or acc is None: break
            handle_delete_account(holder, acc)
        elif choice == 11 and front_end_mode == 'c':
            holder = _inp(test_mode); acc = _inp(test_mode)
            if holder is None or acc is None: break
            handle_disable_account(holder, acc)
        elif choice == 12 and front_end_mode == 'c':
            holder = _inp(test_mode); acc = _inp(test_mode)
            if holder is None or acc is None: break
            handle_change_plan(holder, acc)
        elif (choice == 13 and front_end_mode == 'c') or (choice == 10 and front_end_mode == 'b') or (choice == 2 and front_end_mode == 'a'):
            break
if __name__ == '__main__': main('t' in sys.argv)

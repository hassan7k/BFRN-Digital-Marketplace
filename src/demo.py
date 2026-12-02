"""Run from repository root: python -m src.demo"""
from pprint import pprint
from src.marketplace import Marketplace


def main():
    s = Marketplace()
    s.add_batch('B1', 'P1', 400, 10)
    s.add_batch('B2', 'P2', 600, 10)
    print('\n1. Failed payment (stock unchanged)')
    pprint(s.checkout('C1', {'B1': 2}, False))
    print('Stock:', s.stock('B1'))
    print('\n2. Multi-vendor checkout (amounts in pence)')
    order = s.checkout('C1', {'B1': 2, 'B2': 1})
    pprint(order)
    s.fulfil(order['id'], 'P1')
    s.fulfil(order['id'], 'P2')
    pprint(s.settlements())
    s.checkout('C2', {'B1': 1})
    print('\n3. Food safety complaint and traceability')
    case = s.report_incident('C1', order['id'], 'B1', 'contamination')
    pprint(s.trace(case['id']))
    print('Attempt to buy suspended batch:', s.checkout('C3', {'B1': 1}))
    print('\n4. Administrator confirms incident')
    s.submit_logs(case['id'], {'batch': 'B1', 'hygiene': 'failed'})
    pprint(s.resolve(case['id'], confirmed=True))
    print('Batch:', s.batch('B1'))
    print('Adjusted pending settlements:')
    pprint(s.settlements())


if __name__ == '__main__':
    main()

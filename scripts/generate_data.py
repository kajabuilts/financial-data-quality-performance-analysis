import csv, random, calendar, zipfile
from pathlib import Path
from datetime import date,timedelta
from collections import defaultdict, Counter
from decimal import Decimal, ROUND_HALF_UP
r=random.Random(20261130)
root=Path(__file__).resolve().parents[1]; raw=root/'data'/'raw'; raw.mkdir(parents=True,exist_ok=True); (root/'docs').mkdir(exist_ok=True); (root/'validation').mkdir(exist_ok=True)
def save(name,rows,folder=raw):
    with (folder/name).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def money(c): return f'{c/100:.2f}'
def cents(x):return int(Decimal(str(x)).quantize(Decimal('1'),rounding=ROUND_HALF_UP))
def tax(net,code):return (net+2)//5 if code=='SIM20' else 0
def day(m):return date(2025,m,r.randint(1,calendar.monthrange(2025,m)[1]))
centers=[dict(cost_center_id=f'CC{i+1:02}',region=reg,description=f'{reg} operations') for i,reg in enumerate(['North','South','East','West','Central','International'])]
customers=[dict(customer_id=f'C{i:03}',customer_name=f'Customer {i:03}',segment=r.choice(['Retail','Manufacturing','Wholesale','E-commerce'])) for i in range(1,251)]
suppliers=[dict(supplier_id=f'S{i:03}',supplier_name=f'Supplier {i:03}',supplier_type='Carrier' if i<=45 else ['Warehouse','IT','Administration'][(i-46)%3]) for i in range(1,61)]
accounts=[('1100','Accounts receivable','asset'),('1200','Input tax','asset'),('2100','Accounts payable','liability'),('2200','Output tax','liability'),('4000','Transport revenue','revenue'),('5000','Carrier costs','expense'),('5100','Warehouse costs','expense'),('5200','IT costs','expense'),('5300','Administration costs','expense')]
account_rows=[dict(account_id=a,account_name=b,account_type=c) for a,b,c in accounts]
cat_account={'TRANSPORT_REVENUE':'4000','CARRIER_COST':'5000','WAREHOUSE':'5100','IT':'5200','ADMIN':'5300'}
plan=[]; shipments=[]; inv=[]; gl=[]; pay=[]; truth=[]
# Independent planning assumptions. Actuals sampled around operational volume and unit prices.
for m in range(1,13):
 for ci,cc in enumerate(centers):
    volume=61+ci*2+(12 if m in [9,10,11,12] else 0)
    sales=volume*(620+ci*35)*100; carrier=volume*(465+ci*27)*100
    for cat,amount in [('TRANSPORT_REVENUE',sales),('CARRIER_COST',carrier),('WAREHOUSE',(5400+ci*350)*100),('IT',(2300+ci*150)*100),('ADMIN',(3400+ci*200)*100)]:
        plan.append(dict(month=f'2025-{m:02}',cost_center_id=cc['cost_center_id'],category=cat,budget_eur=money(amount)))
def invoice(dt,typ,party,cc,cat,net,ship='',code=None):
    n=len(inv)+1; iid=f'INV{n:06}'; code=code or ('SIM0' if r.random()<.08 else 'SIM20'); vat=tax(net,code); gross=net+vat
    row=dict(invoice_row_id=f'IR{n:06}',invoice_id=iid,invoice_date=dt.isoformat(),due_date=(dt+timedelta(days=30)).isoformat(),invoice_type=typ,counterparty_id=party,cost_center_id=cc,category=cat,shipment_id=ship,tax_code=code,net_eur=money(net),tax_eur=money(vat),gross_eur=money(gross),currency='EUR')
    inv.append(row)
    # Most posting dates same month, some naturally next month; 2026 January may appear.
    pd=dt+timedelta(days=r.randint(0,5)); entries=[('1100',gross,0),(cat_account[cat],0,net),('2200',0,vat)] if typ=='SALES' else [(cat_account[cat],net,0),('1200',vat,0),('2100',0,gross)]
    for a,d,c in entries:
        if d or c: gl.append(dict(ledger_line_id=f'GL{len(gl)+1:07}',journal_id=f'J{n:06}',invoice_id=iid,posting_date=pd.isoformat(),account_id=a,cost_center_id=cc,debit_eur=money(d),credit_eur=money(c),currency='EUR'))
    # Payments may be unpaid, partial, split or settled; no payment is not automatically anomalous.
    x=r.random(); amounts=[] if x<.045 else [gross//2] if x<.105 else [gross//2,gross-gross//2] if x<.23 else [gross]
    for j,amount in enumerate(amounts):
        pdate=dt+timedelta(days=r.randint(5,45)+j*12)
        pay.append(dict(payment_row_id=f'PR{len(pay)+1:06}',payment_id=f'PAY{len(pay)+1:06}',invoice_id=iid,payment_date=pdate.isoformat(),direction='IN' if typ=='SALES' else 'OUT',amount_eur=money(amount),currency='EUR'))
    return iid
# 5000 shipments, seeded seasonal/regional allocation.
weights=[(m,ci,61+ci*2+(12 if m in [9,10,11,12] else 0)) for m in range(1,13) for ci in range(6)]
for i in range(1,5001):
 m,ci,_=r.choices(weights,weights=[x[2] for x in weights],k=1)[0]; dt=day(m); cc=centers[ci]['cost_center_id']; cust=r.choice(customers)['customer_id']; sup=r.choice(suppliers[:45])['supplier_id']; sid=f'T{i:06}'
 km=r.randint(80,1250); factor=r.uniform(.65,1.35); revenue=cents((620+ci*35)*100*factor); cost=cents((465+ci*27)*100*factor*r.uniform(.8,1.22)*(1.12 if m in [10,11] else 1));
 sale=invoice(dt,'SALES',cust,cc,'TRANSPORT_REVENUE',revenue,sid); purchase=invoice(dt,'PURCHASE',sup,cc,'CARRIER_COST',cost,sid)
 shipments.append(dict(shipment_id=sid,service_date=dt.isoformat(),customer_id=cust,carrier_id=sup,cost_center_id=cc,distance_km=km,sales_invoice_id=sale,carrier_invoice_id=purchase))
for m in range(1,13):
 for ci,cc in enumerate(centers):
    for cat,base in [('WAREHOUSE',5400+ci*350),('IT',2300+ci*150),('ADMIN',3400+ci*200)]:
        candidates=[s for s in suppliers if s['supplier_type']=={'WAREHOUSE':'Warehouse','IT':'IT','ADMIN':'Administration'}[cat]]
        for k in range(3):
            value=cents(base*100/3*r.uniform(.75,1.3)*(1.38 if cat=='IT' and m in [3,4] else 1));invoice(day(m),'PURCHASE',r.choice(candidates)['supplier_id'],cc['cost_center_id'],cat,value)
# Select mutually exclusive original invoices for distinct injected root causes.
chosen=r.sample(inv,125); pos=0
def take(n):
 global pos
 out=chosen[pos:pos+n]; pos+=n;return out
def flag(kind,iid,detail):truth.append(dict(injected_case_id=f'CASE{len(truth)+1:04}',issue_type=kind,invoice_id=iid,detail=detail))
for row in take(15):
 d=row.copy();d['invoice_row_id']=f'IR_DUP{len(truth)+1:04}';inv.append(d);flag('DUPLICATE_INVOICE',row['invoice_id'],d['invoice_row_id'])
for row in take(15):
 iid=row['invoice_id']; gl[:]=[g for g in gl if g['invoice_id']!=iid];flag('MISSING_JOURNAL',iid,'All invoice journal lines removed')
for row in take(15):
 iid=row['invoice_id']; lines=[g for g in gl if g['invoice_id']==iid]; a=cat_account[row['category']]; main=next(g for g in lines if g['account_id']==a); ctrl=next(g for g in lines if g['account_id'] in ['1100','2100']); delta=3750
 for line,col in [(main,'credit_eur' if row['invoice_type']=='SALES' else 'debit_eur'),(ctrl,'debit_eur' if row['invoice_type']=='SALES' else 'credit_eur')]:line[col]=money(cents(Decimal(line[col])*100)+delta)
 flag('LEDGER_NET_MISMATCH',iid,'Balanced journal with net and gross increased by EUR 37.50')
for row in take(10):
 iid=row['invoice_id']; line=next(g for g in gl if g['invoice_id']==iid and g['account_id']==cat_account[row['category']]); col='credit_eur' if row['invoice_type']=='SALES' else 'debit_eur';line[col]=money(cents(Decimal(line[col])*100)+1250);flag('UNBALANCED_JOURNAL',iid,'P&L posting increased by EUR 12.50')
for row in take(15):
 iid=row['invoice_id']; row['tax_eur']=money(cents(Decimal(row['tax_eur'])*100)+999);row['gross_eur']=money(cents(Decimal(row['gross_eur'])*100)+999);flag('TAX_RULE_MISMATCH',iid,'Source tax and gross increased by EUR 9.99')
for row in take(15):
 iid=row['invoice_id']; new=next(c['cost_center_id'] for c in centers if c['cost_center_id']!=row['cost_center_id']);
 for g in gl:
  if g['invoice_id']==iid:g['cost_center_id']=new
 flag('COST_CENTER_MISMATCH',iid,'Journal assigned to a different valid cost center')
for row in take(15):
 iid=row['invoice_id']; lines=[p for p in pay if p['invoice_id']==iid]; paid=sum(cents(Decimal(p['amount_eur'])*100) for p in lines); gross=cents(Decimal(row['gross_eur'])*100); n=len(pay)+1
 pay.append(dict(payment_row_id=f'PR{n:06}',payment_id=f'PAY{n:06}',invoice_id=iid,payment_date=(date.fromisoformat(row['invoice_date'])+timedelta(days=60)).isoformat(),direction='IN' if row['invoice_type']=='SALES' else 'OUT',amount_eur=money(gross-paid+2500),currency='EUR'));flag('OVERPAYMENT',iid,'Total paid exceeds gross by EUR 25.00')
for row in take(15):
 iid=row['invoice_id']; lines=[g for g in gl if g['invoice_id']==iid]; dt=date.fromisoformat(row['invoice_date'])+timedelta(days=65)
 for g in lines:g['posting_date']=dt.isoformat()
 flag('LATE_POSTING',iid,'Posting lag 65 days; review, not proof of error')
# Duplicate payment records (separate roots) and orphan payment records.
used={x['invoice_id'] for x in truth}; eligible=[p for p in pay if p['invoice_id'] not in used]; seen=set()
for p in r.sample(eligible,len(eligible)):
 if p['invoice_id'] in seen:continue
 seen.add(p['invoice_id']); d=p.copy();d['payment_row_id']=f'PR_DUP{len(seen):03}';pay.append(d);flag('DUPLICATE_PAYMENT',p['invoice_id'],d['payment_row_id'])
 if len(seen)==10:break
for i in range(1,11):
 n=len(pay)+1;iid=f'ORPHAN{i:03}';pay.append(dict(payment_row_id=f'PR_ORPHAN{i:03}',payment_id=f'PAY_ORPHAN{i:03}',invoice_id=iid,payment_date='2025-11-15',direction='OUT',amount_eur='150.00',currency='EUR'));flag('ORPHAN_PAYMENT',iid,'No matching source invoice')
for name,rows in [('invoices.csv',inv),('general_ledger.csv',gl),('payments.csv',pay),('budget.csv',plan),('transport_operations.csv',shipments),('customers.csv',customers),('suppliers.csv',suppliers),('cost_centers.csv',centers),('chart_of_accounts.csv',account_rows)]:save(name,rows)
save('injected_cases.csv',truth,root/'validation')
counts={p.name:sum(1 for _ in p.open())-1 for p in sorted(raw.glob('*.csv'))}
(root/'docs'/'data_dictionary.md').write_text('''# Data dictionary and model assumptions

All records are synthetic, fictional, and generated with seed 20261130. The fictional logistics business operates in EUR. The dataset is not a real company's accounts, not a financial statement audit and not a tax compliance exercise.

## Grain and keys

| File | Grain | Keys / links |
|---|---|---|
| invoices.csv | One source invoice row (duplicates intentionally possible) | invoice_row_id unique; invoice_id business key; counterparty_id links to customers or suppliers according to invoice_type; cost_center_id; shipment_id optional for overhead |
| general_ledger.csv | One debit/credit line in an invoice journal | ledger_line_id unique; journal_id groups lines; invoice_id links source; account_id; cost_center_id |
| payments.csv | One recorded settlement row; splits and duplicate records possible | payment_row_id unique; payment_id business key; invoice_id link |
| budget.csv | One month × cost center × P&L category | composite key (month, cost_center_id, category) |
| transport_operations.csv | One shipment | shipment_id; customer_id; carrier_id; cost_center_id; sales_invoice_id; carrier_invoice_id |
| customers.csv | One fictional customer | customer_id |
| suppliers.csv | One fictional supplier | supplier_id |
| cost_centers.csv | One regional cost center | cost_center_id |
| chart_of_accounts.csv | One account | account_id |

## Financial rules (simulation only)

- SIM20 = 20% of net, SIM0 = 0%. These are invented model codes, not a representation of Polish, German or EU VAT law. Round to two decimals. Gross = net + tax. VAT/tax is excluded from revenue and expense calculations.
- Sales journal: debit accounts receivable 1100 (gross), credit revenue 4000 (net), credit output tax 2200 (tax, if nonzero). Purchase journal: debit expense account (net), debit input tax 1200 (tax, if nonzero), credit accounts payable 2100 (gross). Amounts are positive in the debit or credit field, never both. Each journal should balance. Account 5000 = carrier; 5100 = warehouse; 5200 = IT; 5300 = admin.
- Payments are a separate settlement register, not cash journal lines. This is a deliberately incomplete ledger, not a full general ledger or balance sheet. IN = sales receipt; OUT = purchase settlement. Partial, split, unpaid and early/late payments may be legitimate. Compare cumulative settlements to gross after duplicate checks; use payment_date cutoff if doing an as-of report.
- Invoice dates cover 2025; posting and payment dates can extend into 2026. A lag of 0–5 days (including month/year crossover) is normal in this simulation. A lag over 30 days is a review flag, not proof of error.
- Cost centers represent operating regions. For this simulation, all invoice journal lines use the source invoice cost center. Not a general accounting rule.
- Budget is an independently specified synthetic plan, not calculated from observed actuals. It contains positive amounts for revenue and expenses. Compare P&L by posting month for ledger-basis reporting; invoice-date basis is a separate reconciliation view. Use net amounts, not gross, and exclude balance sheet accounts. Variance = actual minus budget; positive cost variance is adverse, positive revenue variance is favorable. Zero budget needs a separate rule.
- Shipment contribution = sales net minus linked carrier net. This is direct-cost contribution, not fully allocated profit. Overheads are not assigned to individual shipments or customers. Company operating result = revenues minus modeled expenses; not statutory profit.
- Reconcile at invoice/journal grain before joins to payments; otherwise one-to-many joins inflate totals. Do not silently drop records or treat flags as corrections. Quantify raw vs. reviewed totals and document decisions. Use integer cents/decimal arithmetic or explicit cent rounding.

## Injected cases

The fixture `validation/injected_cases.csv` identifies intentionally seeded root causes for later testing. Do not use it as input to detection logic. One root cause can create several observed flags; legitimate cases may also require review. The data intentionally contains no genuine business explanations for variances, so report hypotheses as such.

## Row counts (raw, including seeded issues)

'''+''.join(f'- `{k}`: {v:,}\n' for k,v in counts.items()),encoding='utf-8')
(root/'README.md').write_text('''# Financial Data Quality & Performance Analysis

Portfolio project in progress: a fictional logistics business, with a focus on financial data reconciliation, budget variance and operational contribution analysis.

## Goals
- Reconcile invoices, journal entries and payments and document exceptions.
- Compare budget and actual P&L by month and cost center.
- Analyze shipment/customer direct-cost contribution and the impact of data quality.
- Build a reproducible SQL/Python workflow, Excel control workbook and Power BI report.

All data is synthetic. See [model assumptions and data dictionary](docs/data_dictionary.md). This is a learning project, not an audit or tax compliance opinion.

## Status
Data prepared; analysis, validation, reporting and documentation are planned, not completed.
''',encoding='utf-8')
(root/'.gitignore').write_text('.venv/\n__pycache__/\n*.pyc\n*.db\n.env\n~$*\n',encoding='utf-8')
(root/'requirements.txt').write_text('pandas>=2.2,<4\n',encoding='utf-8')
# QA: all row identifiers unique, clean references except known missing roots, shipment links valid, exact case counts.
assert len({x['invoice_row_id'] for x in inv})==len(inv)
assert len({x['ledger_line_id'] for x in gl})==len(gl)
assert len({x['payment_row_id'] for x in pay})==len(pay)
assert len({(x['month'],x['cost_center_id'],x['category']) for x in plan})==len(plan)==360
ids={x['invoice_id'] for x in inv};assert all(x['sales_invoice_id'] in ids and x['carrier_invoice_id'] in ids for x in shipments)
assert len(truth)==135
print(counts, Counter(x['issue_type'] for x in truth))

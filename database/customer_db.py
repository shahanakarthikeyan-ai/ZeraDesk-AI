import os, sqlite3, uuid
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

DB_PATH = os.getenv("CUSTOMER_DB_PATH", os.path.join(os.path.dirname(__file__), "customers.sqlite3"))

def _conn():
    c=sqlite3.connect(DB_PATH)
    c.row_factory=sqlite3.Row
    return c

def init_customer_db():
    with _conn() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS customers(
            id TEXT PRIMARY KEY, full_name TEXT NOT NULL, phone TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL, provider TEXT DEFAULT '', plan_name TEXT DEFAULT '',
            plan_price REAL, validity_date TEXT DEFAULT '', data_allowance_gb REAL,
            support_notes TEXT DEFAULT '', consent_at TEXT NOT NULL,
            created_at TEXT NOT NULL, updated_at TEXT NOT NULL)""")

def register_customer(full_name, phone, password, provider="", plan_name="", plan_price=None,
                      validity_date="", data_allowance_gb=None, support_notes="", consent=False):
    if not consent:
        raise ValueError("Customer consent is required.")
    now=datetime.utcnow().isoformat()
    customer_id="CUS-"+uuid.uuid4().hex[:10].upper()
    with _conn() as c:
        c.execute("""INSERT INTO customers
        (id,full_name,phone,password_hash,provider,plan_name,plan_price,validity_date,
         data_allowance_gb,support_notes,consent_at,created_at,updated_at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (customer_id,full_name.strip(),phone.strip(),generate_password_hash(password),
         provider.strip(),plan_name.strip(),plan_price,validity_date.strip(),
         data_allowance_gb,support_notes.strip(),now,now,now))
    return customer_id

def authenticate(phone,password):
    with _conn() as c:
        row=c.execute("SELECT * FROM customers WHERE phone=?",(phone.strip(),)).fetchone()
    if row and check_password_hash(row["password_hash"],password):
        return public_customer(row)
    return None

def get_customer(customer_id):
    with _conn() as c:
        row=c.execute("SELECT * FROM customers WHERE id=?",(customer_id,)).fetchone()
    return public_customer(row) if row else None

def update_customer(customer_id, data):
    allowed=("full_name","provider","plan_name","plan_price","validity_date","data_allowance_gb","support_notes")
    fields=[]; values=[]
    for key in allowed:
        if key in data:
            fields.append(f"{key}=?"); values.append(data[key])
    if not fields: return get_customer(customer_id)
    fields.append("updated_at=?"); values.append(datetime.utcnow().isoformat())
    values.append(customer_id)
    with _conn() as c:
        c.execute(f"UPDATE customers SET {','.join(fields)} WHERE id=?",values)
    return get_customer(customer_id)

def public_customer(row):
    if not row: return None
    d=dict(row); d.pop("password_hash",None)
    return d

def customer_context(customer):
    if not customer: return ""
    return ("CUSTOMER-PROVIDED PROFILE (not independently verified by a telecom operator): "
      f"name={customer.get('full_name')}; provider={customer.get('provider') or 'not supplied'}; "
      f"plan={customer.get('plan_name') or 'not supplied'}; monthly_price={customer.get('plan_price')}; "
      f"validity_date={customer.get('validity_date') or 'not supplied'}; "
      f"data_allowance_gb={customer.get('data_allowance_gb')}; "
      f"support_notes={customer.get('support_notes') or 'none'}. "
      "Use these details only as customer-provided information. Never claim they were fetched "
      "from the operator or independently verified. If information is missing, ask the customer.")

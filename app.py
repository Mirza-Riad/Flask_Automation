from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector
from functools import wraps
from datetime import date

app = Flask(__name__)
app.secret_key = 'stockmanager_secret_key_2025'

# ─── DATABASE CONNECTION ───────────────────────────────────────
def get_db():
    conn = mysql.connector.connect(
        host='localhost',
        user='root',
        password='',
        database='stock_management',
        charset='utf8mb4'
    )
    return conn

# ─── LOGIN REQUIRED DECORATOR ─────────────────────────────────
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def admin_or_staff_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        if session.get('role') not in ['Admin', 'Staff']:
            return "Access Denied! Admin or Staff only.", 403
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        if session.get('role') != 'Admin':
            return "Access Denied! Admins only.", 403
        return f(*args, **kwargs)
    return decorated


# ─── LOGIN (FIXED) ────────────────────────────────────────────
@app.route('/', methods=['GET', 'POST'])
@app.route('/login', methods=['GET', 'POST'])
def login():
    error = ""
    if request.method == 'POST':
        # HTML ফর্মে input name যাই থাকুক না কেন (identity, phone, বা phone_or_email), এটি ডাটা রিসিভ করবে
        identity = request.form.get('identity') or request.form.get('phone') or request.form.get('phone_or_email')
        password = request.form.get('password')
        
        if not identity or not password:
            error = "Please fill in all fields!"
        else:
            conn = get_db()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM users WHERE phone_or_email=%s AND password=%s", (identity, password))
            user = cursor.fetchone()
            cursor.close()
            conn.close()
            
            if user:
                session['user_id']   = user['id']
                session['role']      = user['role']
                session['user_name'] = user['name']
                session['username']  = user['phone_or_email']
                return redirect(url_for('index'))
            else:
                error = "Invalid login credentials! Please check phone/email or password."
                
    return render_template('login.html', error=error)


# ─── LOGOUT ───────────────────────────────────────────────────
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


# ─── REGISTER ─────────────────────────────────────────────────
@app.route('/register', methods=['GET', 'POST'])
def register():
    msg = ""
    msg_type = ""
    if request.method == 'POST':
        name  = request.form['name']
        phone = request.form['phone']
        role  = request.form['role']
        password = '123456'
        conn = get_db()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id FROM users WHERE phone_or_email=%s", (phone,))
        existing = cursor.fetchone()
        if existing:
            msg = "This phone number is already registered!"
            msg_type = "danger"
        else:
            cursor.execute(
                "INSERT INTO users (name, phone_or_email, password, role) VALUES (%s, %s, %s, %s)",
                (name, phone, password, role)
            )
            conn.commit()
            msg = "Registration successful! Default password is: 123456"
            msg_type = "success"
        cursor.close()
        conn.close()
    return render_template('register.html', msg=msg, msg_type=msg_type)


# ─── DASHBOARD (INDEX) ────────────────────────────────────────
@app.route('/dashboard')
@login_required
def index():
    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    pending_count = 0
    if session['role'] in ['Admin', 'Staff']:
        cursor.execute("SELECT COUNT(*) as total FROM orders WHERE status='Pending'")
        pending_count = cursor.fetchone()['total']

    cursor.execute("SELECT SUM(quantity) as total_qty, SUM(quantity * purchase_price) as total_buy, SUM(quantity * sale_price) as total_sale FROM items")
    stats = cursor.fetchone()
    total_items      = stats['total_qty'] or 0
    total_investment = stats['total_buy'] or 0
    total_revenue    = stats['total_sale'] or 0

    cursor.execute("SELECT * FROM items ORDER BY id DESC")
    items = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('index.html',
        items=items,
        pending_count=pending_count,
        total_items=total_items,
        total_investment=total_investment,
        total_revenue=total_revenue
    )


# ─── ADD ITEM ─────────────────────────────────────────────────
@app.route('/add_item', methods=['GET', 'POST'])
@login_required
def add_item():
    alert_msg  = ""
    alert_type = ""
    today = date.today().isoformat()
    if request.method == 'POST':
        data = (
            request.form['item_name'],
            request.form['item_code'],
            request.form['category'],
            request.form['unit_type'],
            int(request.form['quantity']),
            float(request.form['purchase_price']),
            float(request.form['sale_price']),
            request.form['supplier_name'],
            request.form['stock_date'],
            request.form['description'],
        )
        conn = get_db()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO items (item_name, item_code, category, unit_type, quantity,
                    purchase_price, sale_price, supplier_name, stock_date, description)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """, data)
            conn.commit()
            alert_msg  = "New product added successfully to inventory!"
            alert_type = "success"
        except Exception as e:
            alert_msg  = f"Database Error: {e}"
            alert_type = "danger"
        cursor.close()
        conn.close()
    return render_template('add_item.html', alert_msg=alert_msg, alert_type=alert_type, today=today)


# ─── UPDATE ITEM ──────────────────────────────────────────────
@app.route('/update_item/<int:item_id>', methods=['GET', 'POST'])
@login_required
def update_item(item_id):
    conn   = get_db()
    cursor = conn.cursor(dictionary=True)
    alert_msg  = ""
    alert_type = ""

    if request.method == 'POST':
        data = (
            request.form['item_name'],
            request.form['item_code'],
            request.form['category'],
            request.form['unit_type'],
            int(request.form['quantity']),
            float(request.form['purchase_price']),
            float(request.form['sale_price']),
            request.form['supplier_name'],
            request.form['stock_date'],
            request.form['description'],
            item_id
        )
        cursor.execute("""
            UPDATE items SET item_name=%s, item_code=%s, category=%s, unit_type=%s,
            quantity=%s, purchase_price=%s, sale_price=%s, supplier_name=%s,
            stock_date=%s, description=%s WHERE id=%s
        """, data)
        conn.commit()
        alert_msg  = "Product stock details updated successfully!"
        alert_type = "success"

    cursor.execute("SELECT * FROM items WHERE id=%s", (item_id,))
    item = cursor.fetchone()
    cursor.close()
    conn.close()
    if not item:
        return redirect(url_for('index'))
    return render_template('update_item.html', item=item, alert_msg=alert_msg, alert_type=alert_type)


# ─── DELETE ITEM ──────────────────────────────────────────────
@app.route('/delete_item/<int:item_id>')
@admin_required
def delete_item(item_id):
    conn   = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM items WHERE id=%s", (item_id,))
    conn.commit()
    cursor.close()
    conn.close()
    flash("Item successfully deleted from stock.", "success")
    return redirect(url_for('index'))


# ─── VIEW ITEM ────────────────────────────────────────────────
@app.route('/view_item/<int:item_id>')
@login_required
def view_item(item_id):
    conn   = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM items WHERE id=%s", (item_id,))
    item = cursor.fetchone()
    cursor.close()
    conn.close()
    if not item:
        return "Item not found!", 404
    return render_template('view_item.html', item=item)


# ─── PURCHASE ─────────────────────────────────────────────────
@app.route('/purchase/<int:item_id>', methods=['GET', 'POST'])
@login_required
def purchase(item_id):
    conn   = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM items WHERE id=%s", (item_id,))
    product = cursor.fetchone()
    if not product:
        return "Product not found in stock!", 404

    message = ""
    message_class = ""

    if request.method == 'POST':
        order_qty       = int(request.form['quantity'])
        payment_method  = request.form['payment_method']
        delivery_address = request.form['address']
        user_id         = session['user_id']

        if order_qty > product['quantity']:
            message = f"Error: Not enough stock! Current stock: {product['quantity']} {product['unit_type']}"
            message_class = "alert-danger"
        elif order_qty <= 0:
            message = "Error: Quantity must be at least 1!"
            message_class = "alert-danger"
        else:
            total_cost = float(product['sale_price']) * order_qty
            write_cursor = conn.cursor()
            write_cursor.execute("""
                INSERT INTO orders (user_id, item_id, item_name, item_code, quantity,
                    sale_price, total_price, payment_method, delivery_address)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """, (user_id, item_id, product['item_name'], product['item_code'],
                  order_qty, product['sale_price'], total_cost, payment_method, delivery_address))
            new_qty = product['quantity'] - order_qty
            write_cursor.execute("UPDATE items SET quantity=%s WHERE id=%s", (new_qty, item_id))
            conn.commit()
            write_cursor.close()
            product['quantity'] = new_qty
            message = f"Order placed successfully! {order_qty} {product['unit_type']} deducted. Check 'My Orders'."
            message_class = "alert-success"

    cursor.close()
    conn.close()
    return render_template('purchase.html', product=product, message=message, message_class=message_class)


# ─── MY ORDERS ────────────────────────────────────────────────
@app.route('/my_orders')
@login_required
def my_orders():
    conn   = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM orders WHERE user_id=%s ORDER BY id DESC", (session['user_id'],))
    orders = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('my_orders.html', orders=orders)


# ─── MANAGE ORDERS (Admin/Staff) ──────────────────────────────
@app.route('/manage_orders', methods=['GET', 'POST'])
@admin_or_staff_required
def manage_orders():
    conn   = get_db()
    cursor = conn.cursor(dictionary=True)

    if request.method == 'POST' and 'update_order' in request.form:
        order_id = int(request.form['order_id'])
        note     = request.form['staff_note']
        status   = request.form['status'] 

        # এখানে 'staff_note' কলামের সঠিক নাম ব্যবহার করা হয়েছে
        cursor.execute(
            "UPDATE orders SET status=%s, staff_note=%s WHERE id=%s",
            (status, note, order_id)
        )
        conn.commit()
        cursor.close()
        conn.close()
        flash("Order updated successfully!", "success")
        return redirect(url_for('manage_orders'))

    cursor.execute("""
        SELECT o.*, u.name as customer_name
        FROM orders o JOIN users u ON o.user_id = u.id
        ORDER BY o.id DESC
    """)
    orders = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('manage_orders.html', orders=orders)


# ─── ADD PROJECT ──────────────────────────────────────────────
@app.route('/add_project', methods=['GET', 'POST'])
@admin_or_staff_required
def add_project():
    success_msg = ""
    error_msg   = ""
    if request.method == 'POST':
        project_name     = request.form['project_name']
        service_type     = request.form['service_type']
        material_name    = request.form['material_name']
        material_budget  = float(request.form['material_budget'])
        labor_cost       = float(request.form['labor_cost'])
        expected_revenue = float(request.form['expected_revenue'])
        progress_status  = request.form['progress_status']

        if project_name:
            conn   = get_db()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO projects (project_name, service_type, material_name,
                    material_budget, labor_cost, expected_revenue, progress_status)
                VALUES (%s,%s,%s,%s,%s,%s,%s)
            """, (project_name, service_type, material_name, material_budget,
                  labor_cost, expected_revenue, progress_status))
            conn.commit()
            cursor.close()
            conn.close()
            success_msg = "Project added successfully!"
        else:
            error_msg = "Project Name is required."
    return render_template('add_project.html', success_msg=success_msg, error_msg=error_msg)


# ─── MANAGE PROJECTS ──────────────────────────────────────────
@app.route('/manage_projects')
@admin_or_staff_required
def manage_projects():
    conn   = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM projects ORDER BY id DESC")
    projects = projects = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('manage_projects.html', projects=projects)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
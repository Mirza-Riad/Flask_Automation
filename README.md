# Stock Management System — Flask Version

## PHP থেকে Flask Conversion সম্পূর্ণ ✅

### Project Structure
```
flask_app/
├── app.py                  ← Main Flask application
├── requirements.txt        ← Python dependencies
├── static/
│   └── css/               ← সব CSS files (আগেরটাই রাখা হয়েছে)
│       ├── index.css
│       ├── login.css
│       ├── register.css
│       ├── add_item.css
│       ├── update_item.css
│       ├── view_item.css
│       └── purchase.css
└── templates/             ← Jinja2 HTML templates
    ├── base.html
    ├── login.html
    ├── register.html
    ├── index.html          (Dashboard)
    ├── add_item.html
    ├── update_item.html
    ├── view_item.html
    ├── purchase.html
    ├── my_orders.html
    ├── manage_orders.html
    ├── add_project.html
    └── manage_projects.html
```

## Setup করার নিয়ম

### ধাপ ১: Python ও pip install থাকলে চলবে
```bash
pip install -r requirements.txt
```

### ধাপ ২: MySQL Database setup
- XAMPP চালু রাখো (MySQL শুধু)
- DATABASE.sql ফাইলটা phpMyAdmin এ import করো

### ধাপ ৩: App চালাও
```bash
cd flask_app
python app.py
```

### ধাপ ৪: Browser এ যাও
```
http://localhost:5000
```

## Login Credentials
- **Username:** admin
- **Password:** admin123

## PHP → Flask Route Mapping

| PHP File          | Flask Route             |
|------------------|-------------------------|
| login.php         | /login  (GET, POST)     |
| logout.php        | /logout                 |
| register.php      | /register (GET, POST)   |
| index.php         | /dashboard              |
| add_item.php      | /add_item (GET, POST)   |
| update_item.php   | /update_item/<id>       |
| delete_item.php   | /delete_item/<id>       |
| view_item.php     | /view_item/<id>         |
| purchase.php      | /purchase/<id>          |
| my_orders.php     | /my_orders              |
| manage_orders.php | /manage_orders          |
| add_project.php   | /add_project (GET,POST) |
| manage_projects.php| /manage_projects       |

## কী কী পরিবর্তন হয়েছে

1. **PHP → Python Flask** — সব backend logic Python এ
2. **MySQLi → mysql-connector-python** — Database connection
3. **$_SESSION → Flask session** — User authentication
4. **PHP echo → Jinja2 {{ }}** — Template rendering
5. **header("Location:") → redirect()** — Redirects
6. **CSS ঠিক আগেরমতোই** — Design একদম same থাকবে
7. **SQL queries same** — শুধু placeholder `%s` use হয়েছে

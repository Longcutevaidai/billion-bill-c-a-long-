from __future__ import annotations

import sqlite3
import uuid
from datetime import datetime, date
from pathlib import Path
from html import escape
import streamlit as st
import streamlit.components.v1 as components

# ============================================================
# MI HOUSE POS - Streamlit
# Run: streamlit run app.py
# ============================================================

APP_DIR = Path(__file__).resolve().parent
DB_PATH = APP_DIR / "mi_house.db"
ASSET_DIR = APP_DIR / "assets"
ASSET_DIR.mkdir(exist_ok=True)

st.set_page_config(
    page_title="Mì House | POS",
    page_icon="🍜",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ----------------------------- CSS -----------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&display=swap');
:root { --brown:#542b20; --rust:#a84427; --cream:#f6f5f1; --muted:#887f76; }
html, body, [class*="css"] { font-family:'Be Vietnam Pro',sans-serif; }
.stApp { background:var(--cream); }
.block-container { max-width:1500px; padding-top:1.25rem; padding-bottom:3rem; }
header[data-testid="stHeader"] { background:transparent; }
.hero { background:linear-gradient(115deg,#542b20,#75402d); color:white; padding:20px 24px; border-radius:17px; margin-bottom:18px; }
.hero small { color:#f1d7bd; letter-spacing:1.3px; }
.metric-card { background:white; border:1px solid #ebe5dc; border-radius:14px; padding:15px 16px; min-height:91px; }
.metric-label { color:#887f76; font-size:11px; font-weight:700; letter-spacing:.5px; }
.metric-value { color:#542b20; font-size:23px; font-weight:800; margin-top:5px; }
.product-card { background:#fff; border:1px solid #e9e3da; border-radius:14px; padding:10px; min-height:225px; }
.product-image { height:112px; display:flex; justify-content:center; align-items:center; background:linear-gradient(140deg,#fff0dc,#f2ddc5); border-radius:10px; overflow:hidden; font-size:53px; }
.product-image img { width:100%; height:112px; object-fit:cover; }
.product-name { font-size:14px; font-weight:800; margin-top:9px; min-height:38px; }
.product-desc { color:#887f76; font-size:11px; min-height:17px; }
.product-price { color:#a84427; font-weight:800; margin-top:7px; }
.bill-box { background:#fff; border:1px solid #e9e3da; border-radius:15px; padding:16px; }
.total-line { border-top:1px solid #e9e3da; padding-top:12px; margin-top:10px; font-size:20px; font-weight:800; color:#a84427; }
.preview-paper { max-width:680px; margin:auto; background:white; color:#222; border:1px solid #e2ddd5; border-radius:12px; padding:25px; }
.preview-paper hr { border:0; border-top:1px dashed #aaa; margin:13px 0; }
.preview-row { display:flex; justify-content:space-between; gap:15px; margin:8px 0; }
div.stButton > button { border-radius:9px; font-weight:650; min-height:39px; }
div[data-testid="stTabs"] button { font-weight:700; }
.small-muted { color:#887f76; font-size:12px; }
@media(max-width:700px) {
  .block-container { padding-left: .8rem; padding-right: .8rem; }
  .metric-value { font-size:18px; }
}
</style>
""", unsafe_allow_html=True)

# ----------------------------- DATABASE -----------------------------
def db_connect():
    conn = sqlite3.connect(DB_PATH, timeout=20, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    with db_connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                price INTEGER NOT NULL CHECK(price >= 0),
                description TEXT DEFAULT '',
                emoji TEXT DEFAULT '🍜',
                image_path TEXT DEFAULT '',
                active INTEGER NOT NULL DEFAULT 1
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE NOT NULL,
                created_at TEXT NOT NULL,
                table_no TEXT DEFAULT '',
                customer TEXT DEFAULT '',
                note TEXT DEFAULT '',
                payment_method TEXT NOT NULL,
                subtotal INTEGER NOT NULL,
                discount_percent REAL NOT NULL,
                discount_amount INTEGER NOT NULL,
                vat_percent REAL NOT NULL,
                vat_amount INTEGER NOT NULL,
                service_fee INTEGER NOT NULL,
                total INTEGER NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
                product_id INTEGER,
                product_name TEXT NOT NULL,
                unit_price INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                line_total INTEGER NOT NULL
            )
        """)
        count = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
        if count == 0:
            initial = [
                ("Mì bò kho","Mì nước",55000,"Bò kho đậm vị","🍜",""),
                ("Mì sườn","Mì nước",45000,"Sườn mềm thơm ngon","🍲",""),
                ("Mì hải sản","Mì nước",59000,"Tôm, mực tươi ngon","🦐",""),
                ("Mì gà","Mì nước",42000,"Nước dùng thanh ngọt","🍗",""),
                ("Mì trộn đặc biệt","Mì trộn",50000,"Sốt trộn đặc biệt","🥢",""),
                ("Mì trộn bò","Mì trộn",55000,"Bò xào đậm đà","🥩",""),
                ("Mì trộn cay","Mì trộn",48000,"Sốt cay hấp dẫn","🌶️",""),
                ("Trứng lòng đào","Ăn thêm",10000,"Trứng gà tươi","🍳",""),
                ("Xúc xích","Ăn thêm",12000,"Xúc xích chiên","🌭",""),
                ("Kim chi","Ăn thêm",10000,"Kim chi ăn kèm","🥬",""),
                ("Coca Cola","Nước uống",15000,"Nước ngọt có gas","🥤",""),
                ("Trà đào","Nước uống",20000,"Trà đào mát lạnh","🍑",""),
            ]
            conn.executemany(
                "INSERT INTO products(name,category,price,description,emoji,image_path) VALUES(?,?,?,?,?,?)",
                initial
            )
        conn.commit()

init_db()

# ----------------------------- HELPERS -----------------------------
def money(value):
    return f"{int(round(value)):,}".replace(",", ".") + "đ"

def fetch_products(active_only=True):
    with db_connect() as conn:
        query = "SELECT * FROM products"
        if active_only:
            query += " WHERE active=1"
        query += " ORDER BY id DESC"
        return [dict(row) for row in conn.execute(query).fetchall()]

def fetch_orders():
    with db_connect() as conn:
        rows = conn.execute("SELECT * FROM orders ORDER BY id DESC").fetchall()
        result = []
        for row in rows:
            order = dict(row)
            items = conn.execute(
                "SELECT * FROM order_items WHERE order_id=? ORDER BY id", (order["id"],)
            ).fetchall()
            order["items"] = [dict(x) for x in items]
            result.append(order)
        return result

def next_order_code():
    with db_connect() as conn:
        last = conn.execute("SELECT id FROM orders ORDER BY id DESC LIMIT 1").fetchone()
        next_id = (last["id"] + 1) if last else 1
    return f"MH-{next_id:05d}"

def add_product(name, category, price, description, emoji, image_path):
    with db_connect() as conn:
        conn.execute(
            """INSERT INTO products(name,category,price,description,emoji,image_path)
               VALUES(?,?,?,?,?,?)""",
            (name, category, int(price), description, emoji, image_path)
        )
        conn.commit()

def update_product(product_id, name, category, price, description, emoji, image_path, active):
    with db_connect() as conn:
        conn.execute(
            """UPDATE products SET name=?,category=?,price=?,description=?,emoji=?,
               image_path=?,active=? WHERE id=?""",
            (name, category, int(price), description, emoji, image_path, int(active), product_id)
        )
        conn.commit()

def save_order(order):
    with db_connect() as conn:
        cur = conn.execute(
            """INSERT INTO orders(code,created_at,table_no,customer,note,payment_method,
               subtotal,discount_percent,discount_amount,vat_percent,vat_amount,service_fee,total)
               VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                order["code"], order["created_at"], order["table_no"], order["customer"],
                order["note"], order["payment_method"], order["subtotal"],
                order["discount_percent"], order["discount_amount"], order["vat_percent"],
                order["vat_amount"], order["service_fee"], order["total"]
            )
        )
        order_id = cur.lastrowid
        conn.executemany(
            """INSERT INTO order_items(order_id,product_id,product_name,unit_price,quantity,line_total)
               VALUES(?,?,?,?,?,?)""",
            [
                (order_id, x["product_id"], x["name"], x["price"], x["qty"], x["price"]*x["qty"])
                for x in order["items"]
            ]
        )
        conn.commit()

def calculate():
    subtotal = sum(x["price"] * x["qty"] for x in st.session_state.cart.values())
    discount_pct = float(st.session_state.get("discount_pct", 0))
    vat_pct = float(st.session_state.get("vat_pct", 0))
    service = int(st.session_state.get("service_fee", 0))
    discount = round(subtotal * discount_pct / 100)
    vat = round((subtotal - discount) * vat_pct / 100)
    return {
        "subtotal": subtotal, "discount_percent": discount_pct,
        "discount_amount": discount, "vat_percent": vat_pct,
        "vat_amount": vat, "service_fee": service,
        "total": subtotal - discount + vat + service
    }

def make_order_snapshot():
    totals = calculate()
    return {
        "code": next_order_code(),
        "created_at": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
        "table_no": st.session_state.get("table_no", ""),
        "customer": st.session_state.get("customer_name", ""),
        "note": st.session_state.get("order_note", ""),
        "payment_method": st.session_state.get("payment_method", "Tiền mặt"),
        "items": [
            {"product_id": x["id"], "name": x["name"], "price": x["price"], "qty": x["qty"]}
            for x in st.session_state.cart.values()
        ],
        **totals
    }

def clear_cart_callback():
    st.session_state.cart = {}
    st.session_state.preview_order = None
    st.session_state.pop("table_no", None)
    st.session_state.pop("customer_name", None)
    st.session_state.pop("order_note", None)
    st.session_state.pop("discount_pct", None)
    st.session_state.pop("vat_pct", None)
    st.session_state.pop("service_fee", None)
    st.session_state.pop("payment_method", None)

def add_to_cart(product):
    key = str(product["id"])
    if key in st.session_state.cart:
        st.session_state.cart[key]["qty"] += 1
    else:
        st.session_state.cart[key] = {
            "id": product["id"], "name": product["name"], "price": product["price"],
            "qty": 1, "emoji": product["emoji"], "image_path": product["image_path"]
        }

def change_qty(key, delta):
    if key not in st.session_state.cart:
        return
    st.session_state.cart[key]["qty"] += delta
    if st.session_state.cart[key]["qty"] <= 0:
        del st.session_state.cart[key]

def remove_from_cart(key):
    st.session_state.cart.pop(key, None)

def save_current_order_callback():
    if not st.session_state.cart:
        st.session_state.flash_message = ("warning", "Giỏ hàng đang trống.")
        return
    order = make_order_snapshot()
    save_order(order)
    st.session_state.last_saved_order = order
    st.session_state.flash_message = ("success", f"Đã lưu và thanh toán {order['code']} – {money(order['total'])}.")
    clear_cart_callback()

def receipt_html(order):
    rows = ""
    for item in order["items"]:
        rows += (
            "<tr><td style='padding:8px 0'>"
            f"{escape(item['name'])} × {item['qty']}<br>"
            f"<small>{money(item['price'])}/món</small></td>"
            f"<td style='text-align:right;white-space:nowrap'>{money(item['price']*item['qty'])}</td></tr>"
        )
    table = order.get("table_no", order.get("table", "")) or "Mang đi"
    customer = order.get("customer", "") or "Khách lẻ"
    discount_pct = order.get("discount_percent", order.get("discount_pct", 0))
    discount_amount = order.get("discount_amount", order.get("discount", 0))
    vat_pct = order.get("vat_percent", order.get("vat_pct", 0))
    vat_amount = order.get("vat_amount", order.get("vat", 0))
    service = order.get("service_fee", order.get("service", 0))
    payment = order.get("payment_method", order.get("payment", "Tiền mặt"))
    return f"""
    <div class="preview-paper">
      <div style="text-align:center">
        <div style="font-size:26px;font-weight:800">🍜 MÌ HOUSE</div>
        <div style="font-weight:700;margin:5px 0">HÓA ĐƠN THANH TOÁN</div>
        <small>{escape(order['code'])} · {escape(order['created_at'])}</small>
      </div><hr>
      <div>Bàn: {escape(str(table))}</div><div>Khách hàng: {escape(str(customer))}</div><hr>
      <table style="width:100%;border-collapse:collapse">{rows}</table><hr>
      <div class="preview-row"><span>Tạm tính</span><b>{money(order['subtotal'])}</b></div>
      <div class="preview-row"><span>Giảm giá ({discount_pct:g}%)</span><b>-{money(discount_amount)}</b></div>
      <div class="preview-row"><span>VAT ({vat_pct:g}%)</span><b>{money(vat_amount)}</b></div>
      <div class="preview-row"><span>Phí dịch vụ</span><b>{money(service)}</b></div>
      <div class="preview-row" style="border-top:1px dashed #aaa;padding-top:12px;font-size:19px">
        <b>TỔNG CỘNG</b><b>{money(order['total'])}</b></div>
      <hr><div>Thanh toán: {escape(str(payment))}</div>
      <div>Ghi chú: {escape(order.get('note') or 'Không có')}</div>
      <div style="text-align:center;margin-top:20px">Cảm ơn quý khách! ❤️<br>Hẹn gặp lại!</div>
    </div>
    """

def print_bill_component(order):
    # This embedded page is a dedicated, printable receipt preview.
    markup = receipt_html(order)
    components.html(f"""
    <!doctype html><html><head><meta charset="utf-8">
    <style>
      body{{font-family:Arial,sans-serif;background:#f6f5f1;padding:12px;color:#222}}
      .preview-paper{{max-width:650px;margin:auto;background:#fff;border:1px solid #ddd;border-radius:10px;padding:24px}}
      .preview-paper hr{{border:0;border-top:1px dashed #aaa;margin:13px 0}}
      .preview-row{{display:flex;justify-content:space-between;gap:15px;margin:8px 0}}
      .print-action{{display:block;margin:18px auto;padding:12px 24px;border:0;border-radius:8px;background:#a84427;color:#fff;font-weight:bold;cursor:pointer}}
      @media print{{body{{background:white;padding:0}}.preview-paper{{border:0;max-width:none;padding:0}}.print-action{{display:none}}}}
    </style></head><body>
    {markup}
    <button class="print-action" onclick="window.print()">🖨️ XÁC NHẬN IN HÓA ĐƠN</button>
    </body></html>
    """, height=700, scrolling=True)

# ----------------------------- HEADER -----------------------------
st.markdown("""
<div class="hero">
 <div style="display:flex;align-items:center;gap:15px">
  <div style="font-size:42px">🍜</div>
  <div><div style="font-size:25px;font-weight:800;letter-spacing:1px">MÌ HOUSE</div>
  <small>HỆ THỐNG QUẢN LÝ BÁN HÀNG · POS</small></div>
 </div>
</div>
""", unsafe_allow_html=True)

orders = fetch_orders()
today = date.today().strftime("%d/%m/%Y")
today_orders = [o for o in orders if o["created_at"].startswith(today)]
today_revenue = sum(o["total"] for o in today_orders)
today_items = sum(x["qty"] for x in st.session_state.get("cart", {}).values())

metrics = [
    ("ĐƠN HÔM NAY", str(len(today_orders))),
    ("DOANH THU HÔM NAY", money(today_revenue)),
    ("MÓN TRONG GIỎ", str(today_items)),
    ("MÃ ĐƠN TIẾP THEO", next_order_code()),
]
cols = st.columns(4)
for col, (label, value) in zip(cols, metrics):
    col.markdown(
        f'<div class="metric-card"><div class="metric-label">{label}</div>'
        f'<div class="metric-value">{value}</div></div>', unsafe_allow_html=True
    )

if "flash_message" in st.session_state:
    kind, message = st.session_state.pop("flash_message")
    getattr(st, kind)(message)

sales_tab, history_tab, menu_tab = st.tabs(["🧾 BÁN HÀNG", "📋 LỊCH SỬ ĐƠN", "⚙️ QUẢN LÝ THỰC ĐƠN"])

# ----------------------------- SALES -----------------------------
with sales_tab:
    menu_col, bill_col = st.columns([1.55, 1], gap="large")
    with menu_col:
        st.subheader("Thực đơn")
        search_col, sort_col = st.columns([2, 1])
        search = search_col.text_input("Tìm món", placeholder="Nhập tên món...")
        sort = sort_col.selectbox("Sắp xếp", ["Mặc định", "Giá thấp → cao", "Giá cao → thấp"])
        category = st.radio(
            "Danh mục", ["Tất cả", "Mì nước", "Mì trộn", "Ăn thêm", "Nước uống"],
            horizontal=True, label_visibility="collapsed"
        )
        products = fetch_products()
        filtered = [
            p for p in products
            if (category == "Tất cả" or p["category"] == category)
            and search.casefold() in p["name"].casefold()
        ]
        if sort == "Giá thấp → cao":
            filtered.sort(key=lambda p: p["price"])
        elif sort == "Giá cao → thấp":
            filtered.sort(key=lambda p: p["price"], reverse=True)

        if not filtered:
            st.info("Không tìm thấy món ăn phù hợp.")
        else:
            product_cols = st.columns(3)
            for index, product in enumerate(filtered):
                with product_cols[index % 3]:
                    image_path = product.get("image_path") or ""
                    if image_path and Path(image_path).exists():
                        st.image(image_path, use_container_width=True)
                    else:
                        st.markdown(
                            f'<div class="product-image">{escape(product.get("emoji") or "🍜")}</div>',
                            unsafe_allow_html=True
                        )
                    st.markdown(
                        f'<div class="product-name">{escape(product["name"])}</div>'
                        f'<div class="product-desc">{escape(product.get("description") or "")}</div>'
                        f'<div class="product-price">{money(product["price"])}</div>',
                        unsafe_allow_html=True
                    )
                    if st.button("＋ Thêm vào bill", key=f"add_product_{product['id']}", use_container_width=True):
                        add_to_cart(product)
                        st.rerun()

    with bill_col:
        st.markdown('<div class="bill-box">', unsafe_allow_html=True)
        st.subheader("🛒 Chi tiết hóa đơn")
        st.text_input("Số bàn / Mang đi", key="table_no", placeholder="VD: Bàn 01")
        st.text_input("Tên khách hàng", key="customer_name", placeholder="Khách lẻ")
        if not st.session_state.cart:
            st.info("Chưa có món nào trong giỏ.")
        else:
            for key in list(st.session_state.cart.keys()):
                item = st.session_state.cart[key]
                line1, line2 = st.columns([4, 1])
                line1.markdown(f"**{item['name']}**  \n{money(item['price'])}/món")
                if line2.button("✕", key=f"remove_{key}", help="Xóa món"):
                    remove_from_cart(key)
                    st.rerun()
                q1, q2, q3 = st.columns([1, 1, 3])
                if q1.button("−", key=f"minus_{key}"):
                    change_qty(key, -1)
                    st.rerun()
                if q2.button("+", key=f"plus_{key}"):
                    change_qty(key, 1)
                    st.rerun()
                q3.caption(f"Thành tiền: {money(item['price'] * item['qty'])} · SL {item['qty']}")
                st.divider()

        st.number_input("Giảm giá (%)", min_value=0.0, max_value=100.0, step=1.0, key="discount_pct")
        st.number_input("VAT (%)", min_value=0.0, max_value=100.0, step=1.0, key="vat_pct")
        st.number_input("Phí dịch vụ (đ)", min_value=0, step=1000, key="service_fee")
        total = calculate()
        st.markdown(f"**Tạm tính** <span style='float:right'>{money(total['subtotal'])}</span>", unsafe_allow_html=True)
        st.markdown(f"**Giảm giá** <span style='float:right'>-{money(total['discount_amount'])}</span>", unsafe_allow_html=True)
        st.markdown(f"**VAT** <span style='float:right'>{money(total['vat_amount'])}</span>", unsafe_allow_html=True)
        st.markdown(f"**Phí dịch vụ** <span style='float:right'>{money(total['service_fee'])}</span>", unsafe_allow_html=True)
        st.markdown(
            f'<div class="total-line">TỔNG THANH TOÁN <span style="float:right">{money(total["total"])}</span></div>',
            unsafe_allow_html=True
        )
        st.text_input("Ghi chú món / đơn hàng", key="order_note", placeholder="Không hành, ít cay...")
        st.selectbox("Phương thức thanh toán", ["Tiền mặt", "Chuyển khoản", "Thẻ ngân hàng"], key="payment_method")
        st.markdown("</div>", unsafe_allow_html=True)

        st.write("")
        action1, action2 = st.columns(2)
        action1.button("🧹 Xóa đơn", use_container_width=True, on_click=clear_cart_callback)
        if action2.button("💳 Thanh toán & lưu đơn", type="primary", use_container_width=True):
            if not st.session_state.cart:
                st.warning("Bạn cần chọn ít nhất một món.")
            else:
                completed = make_order_snapshot()
                save_order(completed)
                st.session_state.last_saved_order = completed
                st.session_state.cart = {}
                st.session_state.preview_order = None
                st.session_state.flash_message = ("success", f"Đã thanh toán và lưu đơn {completed['code']} – {money(completed['total'])}.")
                st.rerun()

        if st.button("🖨️ IN BILL – XEM TRƯỚC", use_container_width=True):
            if not st.session_state.cart:
                st.warning("Giỏ hàng trống. Hãy thêm món trước.")
            else:
                st.session_state.preview_order = make_order_snapshot()
                st.rerun()

# ----------------------------- BILL PREVIEW -----------------------------
if st.session_state.get("preview_order"):
    order = st.session_state.preview_order
    st.markdown("---")
    st.subheader("👀 KIỂM TRA HÓA ĐƠN TRƯỚC KHI IN")
    st.caption("Đây là bản xem trước. Kiểm tra món, số lượng, giá và tổng tiền. Chưa có hóa đơn nào được in ở bước này.")
    st.markdown(receipt_html(order), unsafe_allow_html=True)
    back_col, confirm_col = st.columns(2)
    if back_col.button("← QUAY LẠI CHỈNH SỬA", use_container_width=True):
        st.session_state.preview_order = None
        st.rerun()
    if confirm_col.button("TIẾP TỤC ĐẾN MÀN HÌNH IN", type="primary", use_container_width=True):
        st.session_state.print_screen = True
        st.rerun()
    if st.session_state.get("print_screen"):
        st.info("Kiểm tra lại bản in trong khung dưới, sau đó bấm nút XÁC NHẬN IN HÓA ĐƠN.")
        print_bill_component(order)
        if st.button("Đóng màn hình in"):
            st.session_state.preview_order = None
            st.session_state.print_screen = False
            st.rerun()

# ----------------------------- HISTORY -----------------------------
with history_tab:
    st.subheader("Lịch sử hóa đơn")
    all_orders = fetch_orders()
    if not all_orders:
        st.info("Chưa có đơn hàng đã thanh toán.")
    else:
        search_order = st.text_input("Tìm mã bill / tên khách / số bàn", key="history_search")
        filtered_orders = [
            o for o in all_orders
            if search_order.casefold() in (
                o["code"] + " " + o["customer"] + " " + o["table_no"]
            ).casefold()
        ]
        st.caption(f"Có {len(filtered_orders)} hóa đơn phù hợp.")
        for order in filtered_orders:
            with st.expander(f"{order['code']} · {order['created_at']} · {money(order['total'])}"):
                st.write(f"Bàn: {order['table_no'] or 'Mang đi'} · Khách: {order['customer'] or 'Khách lẻ'}")
                for item in order["items"]:
                    st.write(f"- {item['product_name']} × {item['quantity']} = {money(item['line_total'])}")
                st.write(f"Thanh toán: {order['payment_method']}")
                st.write(f"Ghi chú: {order['note'] or 'Không có'}")
                if st.button("Xem / in lại hóa đơn", key=f"reprint_{order['id']}"):
                    # Convert DB row shape to the common receipt format.
                    st.session_state.preview_order = {
                        "code": order["code"], "created_at": order["created_at"],
                        "table_no": order["table_no"], "customer": order["customer"],
                        "note": order["note"], "payment_method": order["payment_method"],
                        "subtotal": order["subtotal"], "discount_percent": order["discount_percent"],
                        "discount_amount": order["discount_amount"], "vat_percent": order["vat_percent"],
                        "vat_amount": order["vat_amount"], "service_fee": order["service_fee"],
                        "total": order["total"],
                        "items": [
                            {"name": x["product_name"], "price": x["unit_price"], "qty": x["quantity"]}
                            for x in order["items"]
                        ]
                    }
                    st.session_state.print_screen = False
                    st.rerun()

# ----------------------------- MENU MANAGEMENT -----------------------------
with menu_tab:
    st.subheader("Thêm món mới")
    with st.form("add_product_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        new_name = c1.text_input("Tên món *")
        new_category = c2.selectbox("Danh mục", ["Mì nước", "Mì trộn", "Ăn thêm", "Nước uống"])
        c3, c4 = st.columns(2)
        new_price = c3.number_input("Giá bán (đ) *", min_value=0, step=1000)
        new_emoji = c4.text_input("Emoji nếu chưa có ảnh", value="🍜", max_chars=8)
        new_desc = st.text_input("Mô tả món")
        new_image = st.file_uploader("Ảnh món (không bắt buộc)", type=["png", "jpg", "jpeg", "webp"], key="new_product_image")
        submitted = st.form_submit_button("＋ THÊM MÓN")
        if submitted:
            if not new_name.strip() or new_price <= 0:
                st.error("Vui lòng nhập tên món và giá bán lớn hơn 0.")
            else:
                image_path = ""
                if new_image is not None:
                    suffix = Path(new_image.name).suffix.lower() or ".png"
                    image_path = str(ASSET_DIR / f"{uuid.uuid4().hex}{suffix}")
                    Path(image_path).write_bytes(new_image.getbuffer())
                add_product(new_name.strip(), new_category, int(new_price), new_desc.strip(), new_emoji or "🍜", image_path)
                st.success("Đã thêm món vào thực đơn.")
                st.rerun()

    st.markdown("---")
    st.subheader("Danh sách món đang bán")
    for product in fetch_products(active_only=False):
        with st.expander(f"{product['emoji']} {product['name']} · {money(product['price'])}"):
            with st.form(f"edit_product_{product['id']}"):
                a, b = st.columns(2)
                edit_name = a.text_input("Tên món", value=product["name"])
                edit_category = b.selectbox(
                    "Danh mục", ["Mì nước", "Mì trộn", "Ăn thêm", "Nước uống"],
                    index=["Mì nước", "Mì trộn", "Ăn thêm", "Nước uống"].index(product["category"])
                )
                c, d = st.columns(2)
                edit_price = c.number_input("Giá (đ)", min_value=0, value=int(product["price"]), step=1000)
                edit_emoji = d.text_input("Emoji", value=product["emoji"], max_chars=8)
                edit_desc = st.text_input("Mô tả", value=product["description"] or "")
                edit_active = st.checkbox("Đang hiển thị trên menu", value=bool(product["active"]))
                replacement_image = st.file_uploader(
                    "Thay ảnh (không bắt buộc)", type=["png", "jpg", "jpeg", "webp"],
                    key=f"replace_image_{product['id']}"
                )
                saved = st.form_submit_button("LƯU THAY ĐỔI")
                if saved:
                    image_path = product["image_path"] or ""
                    if replacement_image is not None:
                        suffix = Path(replacement_image.name).suffix.lower() or ".png"
                        image_path = str(ASSET_DIR / f"{uuid.uuid4().hex}{suffix}")
                        Path(image_path).write_bytes(replacement_image.getbuffer())
                    if not edit_name.strip() or edit_price <= 0:
                        st.error("Tên món và giá bán phải hợp lệ.")
                    else:
                        update_product(
                            product["id"], edit_name.strip(), edit_category, int(edit_price),
                            edit_desc.strip(), edit_emoji or "🍜", image_path, edit_active
                        )
                        st.success("Đã cập nhật món.")
                        st.rerun()

st.markdown(
    "<div style='text-align:center;color:#887f76;font-size:11px;padding:28px 0'>MÌ HOUSE POS · STREAMLIT · DỮ LIỆU LƯU TRONG SQLITE</div>",
    unsafe_allow_html=True
)


import streamlit as st
import streamlit.components.v1 as components
from datetime import datetime
import html

# ==============================
# CẤU HÌNH WEBSITE
# ==============================

st.set_page_config(
    page_title="MÌ NGON NHƯ CHỦ",
    page_icon="🍜",
    layout="wide"
)

# ==============================
# CSS GIAO DIỆN
# ==============================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Be Vietnam Pro', sans-serif;
}

.stApp {
    background-color: #FFF9F0;
}

.main-title {
    background: linear-gradient(120deg, #A83224, #E85D35);
    padding: 28px;
    border-radius: 18px;
    color: white;
    text-align: center;
    margin-bottom: 25px;
}

.main-title h1 {
    font-size: 38px;
    font-weight: 800;
    margin: 0;
}

.main-title p {
    font-size: 15px;
    margin-bottom: 0;
}

.section-title {
    color: #A83224;
    font-size: 25px;
    font-weight: 800;
    margin-top: 15px;
}

div.stButton > button {
    background-color: #B73525;
    color: white;
    border-radius: 10px;
    border: none;
    font-weight: 700;
    min-height: 42px;
}

div.stButton > button:hover {
    background-color: #87251B;
    color: white;
}

.menu-card {
    background: white;
    border-radius: 14px;
    padding: 12px;
    border: 1px solid #F0DDC8;
    margin-bottom: 10px;
}

.price {
    color: #B73525;
    font-size: 20px;
    font-weight: 800;
}

.info {
    background: #FFF0DF;
    padding: 15px;
    border-radius: 12px;
    margin-bottom: 12px;
}

.total {
    background: #A83224;
    color: white;
    padding: 20px;
    border-radius: 14px;
    text-align: center;
}

.total h2 {
    margin: 0;
}

.receipt {
    background: white;
    padding: 25px;
    border: 2px dashed #B73525;
    border-radius: 12px;
    color: #333;
}

.receipt h2 {
    text-align: center;
    color: #A83224;
}

hr {
    border-color: #E8D7C6;
}
</style>
""", unsafe_allow_html=True)

# ==============================
# DỮ LIỆU THỰC ĐƠN
# ==============================

menu = [
    {
        "id": 1,
        "name": "Mì bò đặc biệt",
        "price": 65000,
        "category": "Mì nước",
        "image": "https://images.unsplash.com/photo-1569718212165-3a8278d5f624?w=700"
    },
    {
        "id": 2,
        "name": "Mì cay hải sản",
        "price": 59000,
        "category": "Mì cay",
        "image": "https://www.google.com/imgres?q=m%C3%AC%20b%C3%B2&imgurl=https%3A%2F%2Fmonngonmoingay.com%2Fwp-content%2Fuploads%2F2023%2F08%2Fmy-bo-cay-xuyen-tieu-1024x584.jpg&imgrefurl=https%3A%2F%2Fmonngonmoingay.com%2Fmi-bo-cay-xuyen-tieu%2F&docid=VnO3NTmxbta3IM&tbnid=GZxhuRPK_d6XMM&vet=12ahUKEwif3YKw1NaYAxUYiuEIHQEJHRQQnPAOegUIlgEQAA..i&w=1024&h=584&hcb=2&ved=2ahUKEwif3YKw1NaYAxUYiuEIHQEJHRQQnPAOegUIlgEQAA"
    },
    {
        "id": 3,
        "name": "Mì ramen Nhật Bản",
        "price": 75000,
        "category": "Mì nước",
        "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSgu78wNzNjzdDu4XaIxzbAyfuRkCwmjGIZ_kyNXPLeQA&s=10https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSgu78wNzNjzdDu4XaIxzbAyfuRkCwmjGIZ_kyNXPLeQA&s=10"
    },
    {
        "id": 4,
        "name": "Mì trộn bò",
        "price": 55000,
        "category": "Mì trộn",
        "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTpXuLS4V_RmFdmU8qeSIFzQePSjnxEgFgbUaI257Dgxg&s=10"
    },
    {
        "id": 5,
        "name": "Mì xào hải sản",
        "price": 60000,
        "category": "Mì xào",
        "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSx3_C1eqVggJiPsNPOawgsMI4feDa-QYUYqlcjrEyYWoraNyi5PxVKDuPp&s=10"
    },
    {
        "id": 6,
        "name": "Mì bò viên",
        "price": 45000,
        "category": "Mì nước",
        "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSggtO-qF3LY802PPIQH6k9lTtVAhz0y5p6lwmiTTuGmQ&s=10"
    },
    {
        "id": 7,
        "name": "Trà đào",
        "price": 25000,
        "category": "Đồ uống",
        "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQ0AJQixeU83XJOTJ5vHtEcH3eBgNwCjq0FnI4CP9CLCw&s=10"
    },
    {
        "id": 8,
        "name": "Nước suối",
        "price": 15000,
        "category": "Đồ uống",
        "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcR7rGJvXSUgcDGa68YTKQuiAhvkNwadCK2_Kc927UpArQ&s=10"
    }
]

# ==============================
# KHỞI TẠO SESSION
# ==============================

if "cart" not in st.session_state:
    st.session_state.cart = {}

if "receipt" not in st.session_state:
    st.session_state.receipt = None

def money(value):
    return f"{value:,.0f} VNĐ".replace(",", ".")

def add_to_cart(item, quantity):
    item_id = item["id"]

    if item_id in st.session_state.cart:
        st.session_state.cart[item_id]["quantity"] += quantity
    else:
        st.session_state.cart[item_id] = {
            "name": item["name"],
            "price": item["price"],
            "quantity": quantity
        }

    st.toast(f"Đã thêm {item['name']} vào giỏ hàng!")

# ==============================
# HEADER
# ==============================

st.markdown("""
<div class="main-title">
    <h1>🍜 MÌ NGON NHƯ CHỦ</h1>
    <p>Ngon từng sợi mì - Trọn vị yêu thương</p>
    <p>HỆ THỐNG QUẢN LÝ ĐƠN HÀNG & THANH TOÁN</p>
</div>
""", unsafe_allow_html=True)

# ==============================
# THÔNG TIN KHÁCH HÀNG
# ==============================

st.markdown('<div class="section-title">📋 Thông tin đơn hàng</div>',
            unsafe_allow_html=True)

c1, c2, c3 = st.columns(3)

with c1:
    table_number = st.selectbox(
        "Chọn bàn",
        [f"Bàn {i}" for i in range(1, 21)]
    )

with c2:
    customer_name = st.text_input(
        "Tên khách hàng",
        placeholder="Nhập tên khách hàng..."
    )

with c3:
    payment_method = st.selectbox(
        "Phương thức thanh toán",
        ["Tiền mặt", "Chuyển khoản"]
    )

st.divider()

# ==============================
# DANH SÁCH MÓN ĂN
# ==============================

st.markdown('<div class="section-title">🍜 Thực đơn nhà hàng</div>',
            unsafe_allow_html=True)

categories = ["Tất cả"] + list(dict.fromkeys(
    item["category"] for item in menu
))

selected_category = st.selectbox(
    "Danh mục món ăn",
    categories
)

filtered_menu = [
    item for item in menu
    if selected_category == "Tất cả"
    or item["category"] == selected_category
]

# Hiển thị 3 món mỗi hàng
for start in range(0, len(filtered_menu), 3):
    cols = st.columns(3)

    for col, item in zip(cols, filtered_menu[start:start+3]):
        with col:
            st.markdown('<div class="menu-card">', unsafe_allow_html=True)

            st.image(
                item["image"],
                use_container_width=True
            )

            st.markdown(f"**{item['name']}**")
            st.caption(item["category"])

            st.markdown(
                f'<div class="price">{money(item["price"])}</div>',
                unsafe_allow_html=True
            )

            quantity = st.number_input(
                "Số lượng",
                min_value=1,
                max_value=50,
                value=1,
                step=1,
                key=f"qty_{item['id']}"
            )

            if st.button(
                "➕ Thêm vào giỏ",
                key=f"add_{item['id']}",
                use_container_width=True
            ):
                add_to_cart(item, quantity)

            st.markdown('</div>', unsafe_allow_html=True)

st.divider()

# ==============================
# GIỎ HÀNG
# ==============================

st.markdown('<div class="section-title">🛒 Giỏ hàng của bạn</div>',
            unsafe_allow_html=True)

if not st.session_state.cart:
    st.info("Giỏ hàng hiện đang trống. Vui lòng chọn món ăn!")

else:
    subtotal = 0

    for item_id in list(st.session_state.cart.keys()):
        item = st.session_state.cart[item_id]

        col1, col2, col3, col4 = st.columns([3, 2, 2, 1])

        with col1:
            st.write(f"**{item['name']}**")

        with col2:
            st.write(money(item["price"]))

        with col3:
            new_quantity = st.number_input(
                "SL",
                min_value=1,
                max_value=50,
                value=item["quantity"],
                key=f"cart_qty_{item_id}"
            )

            st.session_state.cart[item_id]["quantity"] = new_quantity

        with col4:
            if st.button("🗑️", key=f"delete_{item_id}"):
                del st.session_state.cart[item_id]
                st.rerun()

        item_total = item["price"] * item["quantity"]
        subtotal += item_total

        st.caption(f"Thành tiền: {money(item_total)}")
        st.divider()

    st.markdown(
        f"""
        <div class="total">
            <p>TỔNG THANH TOÁN</p>
            <h2>{money(subtotal)}</h2>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.write("")

    pay_col, clear_col = st.columns(2)

    with pay_col:
        checkout = st.button(
            "💳 THANH TOÁN",
            use_container_width=True
        )

    with clear_col:
        clear_cart = st.button(
            "❌ XÓA GIỎ HÀNG",
            use_container_width=True
        )

    if clear_cart:
        st.session_state.cart = {}
        st.session_state.receipt = None
        st.rerun()

    if checkout:
        if not st.session_state.cart:
            st.warning("Vui lòng chọn món trước khi thanh toán!")
        else:
            receipt_items = [
                {
                    "name": item["name"],
                    "price": item["price"],
                    "quantity": item["quantity"],
                    "total": item["price"] * item["quantity"]
                }
                for item in st.session_state.cart.values()
            ]

            total = sum(item["total"] for item in receipt_items)

            st.session_state.receipt = {
                "items": receipt_items,
                "total": total,
                "table": table_number,
                "customer": customer_name or "Khách lẻ",
                "payment": payment_method,
                "time": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
                "code": datetime.now().strftime("MNC%Y%m%d%H%M%S")
            }

            st.session_state.cart = {}
            st.rerun()

# ==============================
# HÓA ĐƠN THANH TOÁN
# ==============================

if st.session_state.receipt:

    receipt = st.session_state.receipt

    st.divider()

    st.markdown(
        '<div class="section-title">🧾 HÓA ĐƠN THANH TOÁN</div>',
        unsafe_allow_html=True
    )

    st.success("Thanh toán thành công! Đây là hóa đơn để kiểm tra.")

    st.markdown(
        f"""
        <div class="receipt">
            <h2>🍜 MÌ NGON NHƯ CHỦ</h2>
            <p style="text-align:center">HÓA ĐƠN THANH TOÁN</p>
            <hr>
            <p><b>Mã hóa đơn:</b> {html.escape(receipt['code'])}</p>
            <p><b>Thời gian:</b> {html.escape(receipt['time'])}</p>
            <p><b>Khách hàng:</b> {html.escape(receipt['customer'])}</p>
            <p><b>Bàn:</b> {html.escape(receipt['table'])}</p>
            <p><b>Thanh toán:</b> {html.escape(receipt['payment'])}</p>
            <hr>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Bảng hóa đơn
    import pandas as pd

    bill_data = []

    for item in receipt["items"]:
        bill_data.append({
            "Tên món": item["name"],
            "Đơn giá": money(item["price"]),
            "Số lượng": item["quantity"],
            "Thành tiền": money(item["total"])
        })

    st.dataframe(
        pd.DataFrame(bill_data),
        use_container_width=True,
        hide_index=True
    )

    st.markdown(
        f"""
        <div class="total">
            <p>TỔNG CỘNG</p>
            <h2>{money(receipt['total'])}</h2>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("""
    <div style="text-align:center; padding:15px;">
        <b>Cảm ơn quý khách đã ghé MÌ NGON NHƯ CHỦ!</b><br>
        Hẹn gặp lại quý khách ❤️
    </div>
    """, unsafe_allow_html=True)

    # Tạo nội dung để in
    rows = ""

    for item in receipt["items"]:
        rows += f"""
        <tr>
            <td>{html.escape(item['name'])}</td>
            <td>{money(item['price'])}</td>
            <td>{item['quantity']}</td>
            <td>{money(item['total'])}</td>
        </tr>
        """

    print_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="UTF-8">
    <style>
        body {{ font-family: Arial; padding: 20px; color: #222; }}
        h2, p.center {{ text-align: center; }}
        table {{ width: 100%; border-collapse: collapse; }}
        th, td {{ border-bottom: 1px solid #ddd; padding: 9px 5px; text-align: left; }}
        th {{ background: #f5eee7; }}
        .sum {{ text-align: right; font-size: 21px; font-weight: bold; }}
        .center {{ text-align: center; }}
        button {{ padding: 12px 22px; background: #A83224; color: white;
                  border: 0; border-radius: 6px; cursor: pointer; }}
        @media print {{ button {{ display: none; }} }}
    </style>
    </head>
    <body>
        <h2>🍜 MÌ NGON NHƯ CHỦ</h2>
        <p class="center">HÓA ĐƠN THANH TOÁN</p>
        <hr>
        <p>Mã hóa đơn: {html.escape(receipt['code'])}</p>
        <p>Ngày giờ: {html.escape(receipt['time'])}</p>
        <p>Khách hàng: {html.escape(receipt['customer'])}</p>
        <p>Bàn: {html.escape(receipt['table'])}</p>
        <p>Thanh toán: {html.escape(receipt['payment'])}</p>
        <table>
            <thead>
                <tr>
                    <th>Tên món</th>
                    <th>Đơn giá</th>
                    <th>SL</th>
                    <th>Thành tiền</th>
                </tr>
            </thead>
            <tbody>{rows}</tbody>
        </table>
        <p class="sum">Tổng cộng: {money(receipt['total'])}</p>
        <hr>
        <p class="center">Cảm ơn quý khách và hẹn gặp lại!</p>
        <div class="center">
            <button onclick="window.print()">IN HÓA ĐƠN</button>
        </div>
    </body>
    </html>
    """

    components.html(
        print_html,
        height=120,
        scrolling=False
    )

    if st.button("➕ TẠO ĐƠN HÀNG MỚI", use_container_width=True):
        st.session_state.receipt = None
        st.rerun()

# ==============================
# FOOTER
# ==============================

st.divider()

st.markdown("""
<div style="text-align:center;color:#997D68;padding:15px;">
    © 2026 MÌ NGON NHƯ CHỦ | HỆ THỐNG QUẢN LÝ NHÀ HÀNG
</div>
""", unsafe_allow_html=True)

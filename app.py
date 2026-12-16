import html
from datetime import datetime
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from google import genai
from google.genai import types

# ==============================
# CẤU HÌNH WEBSITE & GEMINI
# ==============================

GEMINI_MODEL = "gemini-3.5-flash-lite"

st.set_page_config(
    page_title="MÌ NGON NHƯ CHỦ",
    page_icon="🍜",
    layout="wide"
)

# ==============================
# CSS GIAO DIỆN HÀI HÒA & DỄ ĐỌC
# ==============================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Be Vietnam Pro', sans-serif;
    color: #261812;
}

.stApp {
    background-color: #FFF9F0;
    color: #261812;
}

/* Header */
.main-title {
    background: linear-gradient(120deg, #9E2A1C, #D9532F);
    padding: 28px 24px;
    border-radius: 18px;
    color: #FFFFFF;
    text-align: center;
    margin-bottom: 24px;
    box-shadow: 0 8px 22px rgba(158, 42, 28, 0.16);
}

.main-title h1 {
    font-size: 36px;
    font-weight: 800;
    margin: 0 0 6px 0;
    color: #FFFFFF !important;
}

.main-title p {
    font-size: 15px;
    margin: 2px 0;
    color: #FFF4EC !important;
}

/* Tiêu đề từng khu vực */
.section-title {
    color: #9E2A1C !important;
    font-size: 24px;
    font-weight: 800;
    margin-top: 12px;
    margin-bottom: 12px;
}

/* Nhãn & văn bản chung */
label, .stMarkdown, .stMarkdown p, .stMarkdown span, .stMarkdown li {
    color: #261812 !important;
}

.stCaption, [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * {
    color: #6B5247 !important;
    font-weight: 500;
}

/* Ô nhập liệu, selectbox, number_input */
div[data-baseweb="select"] > div,
div[data-baseweb="input"] > div,
div[data-testid="stNumberInput"] input {
    background-color: #FFFFFF !important;
    color: #261812 !important;
    border-color: #DFC7AE !important;
    border-radius: 10px !important;
}

div[data-baseweb="select"] span,
div[data-baseweb="input"] input,
div[data-testid="stNumberInput"] input {
    color: #261812 !important;
    -webkit-text-fill-color: #261812 !important;
}

div[data-baseweb="input"] input::placeholder {
    color: #8E766B !important;
    -webkit-text-fill-color: #8E766B !important;
}

/* Nút +/- của number_input */
div[data-testid="stNumberInput"] button {
    background-color: #F7ECE0 !important;
    color: #261812 !important;
    border-color: #DFC7AE !important;
}

div[data-testid="stNumberInput"] button svg {
    fill: #261812 !important;
}

/* Dropdown menu */
ul[role="listbox"] {
    background-color: #FFFFFF !important;
    color: #261812 !important;
}

ul[role="listbox"] li {
    color: #261812 !important;
}

ul[role="listbox"] li:hover {
    background-color: #FDECE2 !important;
}

/* Nút bấm chính */
div.stButton > button {
    background-color: #B33020;
    color: #FFFFFF !important;
    border-radius: 10px;
    border: none;
    font-weight: 700;
    min-height: 42px;
    transition: background-color 0.2s ease;
}

div.stButton > button *,
div.stButton > button p,
div.stButton > button span {
    color: #FFFFFF !important;
}

div.stButton > button:hover {
    background-color: #851F14;
    color: #FFFFFF !important;
}

/* Thẻ món ăn */
.menu-card {
    background: #FFFFFF;
    border-radius: 14px;
    padding: 14px;
    border: 1px solid #EAD6C0;
    margin-bottom: 14px;
    box-shadow: 0 4px 12px rgba(66, 35, 18, 0.05);
}

.dish-name {
    color: #261812 !important;
    font-size: 18px;
    font-weight: 700;
    margin-top: 8px;
    margin-bottom: 2px;
}

.dish-category {
    color: #6E554A !important;
    font-size: 13px;
    font-weight: 600;
    margin-bottom: 6px;
}

.price {
    color: #B33020 !important;
    font-size: 20px;
    font-weight: 800;
    margin-bottom: 8px;
}

/* Khung tổng tiền */
.total {
    background: linear-gradient(120deg, #9E2A1C, #C43B28);
    color: #FFFFFF;
    padding: 20px;
    border-radius: 14px;
    text-align: center;
    box-shadow: 0 6px 16px rgba(158, 42, 28, 0.15);
}

.total p {
    margin: 0 0 4px 0;
    font-size: 14px;
    font-weight: 600;
    letter-spacing: 0.5px;
    color: #FFEAE2 !important;
}

.total h2 {
    margin: 0;
    font-size: 30px;
    font-weight: 800;
    color: #FFFFFF !important;
}

/* Hóa đơn */
.receipt {
    background: #FFFFFF;
    padding: 24px;
    border: 2px dashed #B33020;
    border-radius: 14px;
    color: #261812;
}

.receipt h2 {
    text-align: center;
    color: #9E2A1C !important;
    margin-top: 0;
}

.receipt p {
    color: #261812 !important;
    margin: 6px 0;
}

/* Khu vực chat */
[data-testid="stChatMessage"] {
    background-color: #FFFFFF !important;
    border: 1px solid #EAD6C0 !important;
    border-radius: 12px !important;
    padding: 10px 14px !important;
    margin-bottom: 8px !important;
}

[data-testid="stChatMessageContent"],
[data-testid="stChatMessageContent"] p,
[data-testid="stChatMessageContent"] li,
[data-testid="stChatMessageContent"] strong {
    color: #261812 !important;
}

/* Khung bao quanh chat input sáng màu đồng bộ */
[data-testid="stChatInput"],
[data-testid="stChatInput"] > div,
[data-testid="stChatInput"] > div > div {
    background-color: #FFFFFF !important;
    color: #261812 !important;
    border-color: #DFC7AE !important;
    border-radius: 12px !important;
}

[data-testid="stChatInput"] textarea {
    background-color: #FFFFFF !important;
    color: #261812 !important;
    -webkit-text-fill-color: #261812 !important;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: #8E766B !important;
    -webkit-text-fill-color: #8E766B !important;
}

[data-testid="stChatInput"] button {
    background-color: #B33020 !important;
    color: #FFFFFF !important;
    border-radius: 8px !important;
}

[data-testid="stChatInput"] button svg {
    fill: #FFFFFF !important;
}

/* Hộp cảnh báo st.warning / st.info / st.success dễ đọc trên nền sáng */
div[data-testid="stAlert"] {
    background-color: #FFF4D6 !important;
    border: 1px solid #E5B84B !important;
    border-radius: 10px !important;
}

div[data-testid="stAlert"],
div[data-testid="stAlert"] * {
    color: #5C3B00 !important;
}

hr {
    border-color: #E5D1BC;
}
</style>
""", unsafe_allow_html=True)

# ==============================
# DỮ LIỆU THỰC ĐƠN
# ==============================

MENU = [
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
        "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcR8WZ1WRxPaOez5HcnYdc1TjIa5mVJF0uT6whhsTqk3Gw&s=10"
    },
    {
        "id": 3,
        "name": "Mì ramen Nhật Bản",
        "price": 75000,
        "category": "Mì nước",
        "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSgu78wNzNjzdDu4XaIxzbAyfuRkCwmjGIZ_kyNXPLeQA&s=10"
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

if "orders" not in st.session_state:
    st.session_state.orders = []

if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = [
        {
            "role": "assistant",
            "content": "Xin chào! Tôi là trợ lý ảo của **MÌ NGON NHƯ CHỦ**. Bạn cần gợi ý món, tính combo theo ngân sách hay kiểm tra giỏ hàng?"
        }
    ]


def money(value: int | float) -> str:
    return f"{value:,.0f} VNĐ".replace(",", ".")


def add_to_cart(item: dict, quantity: int):
    item_id = item["id"]
    qty = max(1, int(quantity))
    if item_id in st.session_state.cart:
        st.session_state.cart[item_id]["quantity"] += qty
    else:
        st.session_state.cart[item_id] = {
            "name": item["name"],
            "price": item["price"],
            "quantity": qty
        }
    reset_key = f"qty_reset_{item_id}"
    st.session_state[reset_key] = st.session_state.get(reset_key, 0) + 1
    st.toast(f"Đã thêm {qty} x {item['name']} vào giỏ hàng!")



def build_restaurant_context(table_num: str, cust_name: str, pay_method: str) -> str:
    menu_lines = [
        f"- #{m['id']} {m['name']} ({m['category']}): {money(m['price'])}"
        for m in MENU
    ]
    if st.session_state.cart:
        cart_lines = []
        cart_sum = 0
        for item in st.session_state.cart.values():
            line_total = item["price"] * item["quantity"]
            cart_sum += line_total
            cart_lines.append(
                f"- {item['name']} x{item['quantity']} = {money(line_total)}"
            )
        cart_summary = "\n".join(cart_lines) + f"\nTổng giỏ hàng hiện tại: {money(cart_sum)}"
    else:
        cart_summary = "Giỏ hàng hiện đang trống."

    receipt_summary = "Chưa có hóa đơn thanh toán nào gần đây."
    if st.session_state.receipt:
        r = st.session_state.receipt
        receipt_summary = (
            f"Mã {r['code']}, Bàn {r['table']}, Khách: {r['customer']}, "
            f"Thanh toán: {r['payment']}, Tổng: {money(r['total'])}"
        )

    return f"""
Bạn là trợ lý chăm sóc khách hàng và hỗ trợ nhân viên cho quán ăn "MÌ NGON NHƯ CHỦ".
Hãy trả lời ngắn gọn, thân thiện, rõ ràng bằng tiếng Việt. Chỉ dùng giá và món có trong thực đơn dưới đây.

THỰC ĐƠN HIỆN TẠI:
{chr(10).join(menu_lines)}

THÔNG TIN ĐƠN ĐANG CHỌN:
- Bàn: {table_num}
- Khách hàng: {cust_name.strip() or "Khách lẻ"}
- Phương thức thanh toán: {pay_method}

GIỎ HÀNG HIỆN TẠI:
{cart_summary}

HÓA ĐƠN GẦN NHẤT:
{receipt_summary}
"""


def ask_gemini_chatbot(prompt_text: str, api_key: str, system_instruction: str) -> str:
    client = genai.Client(api_key=api_key.strip())

    contents = []
    for msg in st.session_state.chat_messages:
        role = "user" if msg["role"] == "user" else "model"
        contents.append(
            types.Content(
                role=role,
                parts=[types.Part.from_text(text=msg["content"])]
            )
        )

    contents.append(
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=prompt_text)]
        )
    )

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=0.6,
        ),
    )
    return response.text or "Xin lỗi, tôi chưa tạo được câu trả lời lúc này."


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

st.markdown('<div class="section-title">📋 Thông tin đơn hàng</div>', unsafe_allow_html=True)

c1, c2, c3 = st.columns(3)

with c1:
    table_number = st.selectbox("Chọn bàn", [f"Bàn {i}" for i in range(1, 21)])

with c2:
    customer_name = st.text_input("Tên khách hàng", placeholder="Nhập tên khách hàng...")

with c3:
    payment_method = st.selectbox("Phương thức thanh toán", ["Tiền mặt", "Chuyển khoản"])

st.divider()

# ==============================
# BỐ CỤC CHÍNH: THỰC ĐƠN + GIỎ HÀNG (TRÁI) & CHATBOT GEMINI (PHẢI)
# ==============================

main_col, chat_col = st.columns([2.2, 1.0], gap="large")

with main_col:
    st.markdown('<div class="section-title">🍜 Thực đơn nhà hàng</div>', unsafe_allow_html=True)

    categories = ["Tất cả"] + list(dict.fromkeys(item["category"] for item in MENU))
    selected_category = st.selectbox("Danh mục món ăn", categories)

    filtered_menu = [
        item for item in MENU
        if selected_category == "Tất cả" or item["category"] == selected_category
    ]

    for start in range(0, len(filtered_menu), 3):
        cols = st.columns(3)
        for col, item in zip(cols, filtered_menu[start:start + 3]):
            with col:
                st.markdown('<div class="menu-card">', unsafe_allow_html=True)
                st.image(item["image"], use_container_width=True)
                st.markdown(
                    f"""
                    <div class="dish-name">{html.escape(item['name'])}</div>
                    <div class="dish-category">{html.escape(item['category'])}</div>
                    <div class="price">{money(item['price'])}</div>
                    """,
                    unsafe_allow_html=True
                )

                qty_key = f"qty_{item['id']}"
                quantity = st.number_input(
                    "Số lượng",
                    min_value=1,
                    max_value=50,
                    value=1,
                    step=1,
                    key=qty_key
                )

                                if st.button(
                    "➕ Thêm vào giỏ",
                    key=f"add_{item['id']}",
                    use_container_width=True
                ):
                    add_to_cart(item, quantity)
                    st.rerun()


    st.divider()

    # ==============================
    # GIỎ HÀNG
    # ==============================

    st.markdown('<div class="section-title">🛒 Giỏ hàng của bạn</div>', unsafe_allow_html=True)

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

            item_total = item["price"] * st.session_state.cart[item_id]["quantity"]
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
            checkout = st.button("💳 THANH TOÁN", use_container_width=True)

        with clear_col:
            clear_cart = st.button("❌ XÓA GIỎ HÀNG", use_container_width=True)

        if clear_cart:
            st.session_state.cart = {}
            st.rerun()

        if checkout:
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
            now = datetime.now()

            receipt_data = {
                "items": receipt_items,
                "total": total,
                "table": table_number,
                "customer": customer_name.strip() or "Khách lẻ",
                "payment": payment_method,
                "time": now.strftime("%d/%m/%Y %H:%M:%S"),
                "code": now.strftime("MNC%Y%m%d%H%M%S")
            }

            st.session_state.receipt = receipt_data
            st.session_state.orders.append(receipt_data)
            st.session_state.cart = {}
            st.rerun()

with chat_col:
    st.markdown('<div class="section-title">🤖 Chatbot Gemini</div>', unsafe_allow_html=True)
    st.caption(f"Model: {GEMINI_MODEL}")

    default_key = ""
    try:
        default_key = str(st.secrets.get("GEMINI_API_KEY", ""))
    except Exception:
        default_key = ""

    gemini_api_key = st.text_input(
        "Gemini API Key",
        value=default_key,
        type="password",
        placeholder="Nhập Gemini API key...",
        help="Có thể cấu hình sẵn GEMINI_API_KEY trong .streamlit/secrets.toml"
    )

    if st.button("🧹 Xóa đoạn chat", use_container_width=True):
        st.session_state.chat_messages = [
            {
                "role": "assistant",
                "content": "Đã làm mới cuộc trò chuyện. Bạn cần hỗ trợ gì thêm?"
            }
        ]
        st.rerun()

    chat_box = st.container(height=420)
    with chat_box:
        for msg in st.session_state.chat_messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

    user_prompt = st.chat_input("Hỏi về thực đơn, gợi ý món, giỏ hàng...")

    if user_prompt:
        if not gemini_api_key.strip():
            st.warning("Vui lòng nhập Gemini API key trước khi gửi tin nhắn.")
        else:
            st.session_state.chat_messages.append({"role": "user", "content": user_prompt})
            system_ctx = build_restaurant_context(table_number, customer_name, payment_method)

            with chat_box:
                with st.chat_message("user"):
                    st.markdown(user_prompt)
                with st.chat_message("assistant"):
                    with st.spinner("Gemini đang phản hồi..."):
                        try:
                            reply_text = ask_gemini_chatbot(
                                user_prompt,
                                gemini_api_key,
                                system_ctx
                            )
                        except Exception as exc:
                            reply_text = f"Lỗi khi gọi Gemini API: {exc}"
                    st.markdown(reply_text)

            st.session_state.chat_messages.append({"role": "assistant", "content": reply_text})
            st.rerun()

# ==============================
# HÓA ĐƠN THANH TOÁN
# ==============================

if st.session_state.receipt:
    receipt = st.session_state.receipt
    st.divider()
    st.markdown('<div class="section-title">🧾 HÓA ĐƠN THANH TOÁN</div>', unsafe_allow_html=True)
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

    bill_df = pd.DataFrame([
        {
            "Tên món": item["name"],
            "Đơn giá": money(item["price"]),
            "Số lượng": item["quantity"],
            "Thành tiền": money(item["total"])
        }
        for item in receipt["items"]
    ])

    st.dataframe(bill_df, use_container_width=True, hide_index=True)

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
    <div style="text-align:center; padding:15px; color:#261812;">
        <b>Cảm ơn quý khách đã ghé MÌ NGON NHƯ CHỦ!</b><br>
        Hẹn gặp lại quý khách ❤️
    </div>
    """, unsafe_allow_html=True)

    rows = "".join(
        f"""
        <tr>
            <td>{html.escape(item['name'])}</td>
            <td>{money(item['price'])}</td>
            <td>{item['quantity']}</td>
            <td>{money(item['total'])}</td>
        </tr>
        """
        for item in receipt["items"]
    )

    print_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="UTF-8">
    <style>
        body {{ font-family: Arial, sans-serif; padding: 12px 20px; color: #222; margin: 0; }}
        .center {{ text-align: center; }}
        button {{
            padding: 12px 24px;
            background: #B33020;
            color: white;
            border: 0;
            border-radius: 8px;
            font-weight: bold;
            cursor: pointer;
        }}
        .print-only {{ display: none; }}
        @media print {{
            .no-print {{ display: none; }}
            .print-only {{ display: block; }}
            h2, p.p-center {{ text-align: center; }}
            table {{ width: 100%; border-collapse: collapse; }}
            th, td {{ border-bottom: 1px solid #ddd; padding: 9px 5px; text-align: left; }}
            th {{ background: #f5eee7; }}
            .sum {{ text-align: right; font-size: 21px; font-weight: bold; }}
        }}
    </style>
    </head>
    <body>
        <div class="center no-print">
            <button onclick="window.print()">🖨️ IN HÓA ĐƠN</button>
        </div>
        <div class="print-only">
            <h2>🍜 MÌ NGON NHƯ CHỦ</h2>
            <p class="p-center">HÓA ĐƠN THANH TOÁN</p>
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
            <p class="p-center">Cảm ơn quý khách và hẹn gặp lại!</p>
        </div>
    </body>
    </html>
    """

    components.html(print_html, height=70, scrolling=False)

    if st.button("➕ TẠO ĐƠN HÀNG MỚI", use_container_width=True):
        st.session_state.receipt = None
        st.rerun()

# ==============================
# FOOTER
# ==============================

st.divider()

st.markdown("""
<div style="text-align:center;color:#6E554A;padding:15px;font-weight:500;">
    © 2026 MÌ NGON NHƯ CHỦ | HỆ THỐNG QUẢN LÝ NHÀ HÀNG
</div>
""", unsafe_allow_html=True)

import html
import os
from datetime import datetime
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from google import genai
from google.genai import types
from supabase import create_client, Client

# ==============================
# CẤU HÌNH WEBSITE & GEMINI
# ==============================

GEMINI_MODEL = "gemini-3.5-flash-lite"


# ==============================
# CẤU HÌNH & HÀM KẾT NỐI SUPABASE
# ==============================

SUPABASE_TABLE = "orders"


def get_secret_value(name: str, default: str = "") -> str:
    """Đọc cấu hình từ Streamlit secrets hoặc biến môi trường."""
    try:
        value = st.secrets.get(name, default)
        if value:
            return str(value).strip()
    except Exception:
        pass
    return os.getenv(name, default).strip()


@st.cache_resource
def get_supabase_client() -> Client | None:
    """Tạo kết nối Supabase. Kết quả được cache trong phiên chạy ứng dụng."""
    supabase_url = get_secret_value("SUPABASE_URL")
    # Ưu tiên service role key vì ứng dụng Streamlit thực hiện thao tác DB ở phía server.
    # Tuyệt đối không đưa key này vào giao diện hoặc mã JavaScript phía trình duyệt.
    supabase_key = (
        get_secret_value("SUPABASE_SERVICE_ROLE_KEY")
        or get_secret_value("SUPABASE_KEY")
    )

    if not supabase_url or not supabase_key:
        return None

    try:
        return create_client(supabase_url, supabase_key)
    except Exception as exc:
        st.error(f"Không thể khởi tạo kết nối Supabase: {exc}")
        return None


def save_order_to_supabase(order: dict) -> tuple[bool, str]:
    """Lưu một hóa đơn vào bảng orders trên Supabase."""
    client = get_supabase_client()
    if client is None:
        return False, (
            "Chưa cấu hình Supabase. Vui lòng khai báo SUPABASE_URL và "
            "SUPABASE_SERVICE_ROLE_KEY trong .streamlit/secrets.toml."
        )

    payload = {
        "order_code": order["code"],
        "table_number": order["table"],
        "customer_name": order["customer"],
        "payment_method": order["payment"],
        "items": order["items"],
        "total": int(order["total"]),
        "order_time": order["time"],
    }

    try:
        client.table(SUPABASE_TABLE).insert(payload).execute()
        return True, "Đã lưu hóa đơn lên Supabase thành công."
    except Exception as exc:
        return False, f"Không thể lưu hóa đơn lên Supabase: {exc}"


def get_order_history(limit: int = 100) -> tuple[list[dict], str | None]:
    """Lấy lịch sử đơn hàng mới nhất từ Supabase."""
    client = get_supabase_client()
    if client is None:
        return [], "Chưa cấu hình kết nối Supabase."

    try:
        response = (
            client.table(SUPABASE_TABLE)
            .select(
                "order_code, table_number, customer_name, payment_method, "
                "items, total, order_time, created_at"
            )
            .order("created_at", desc=True)
            .limit(limit)
            .execute()
        )
        return response.data or [], None
    except Exception as exc:
        return [], f"Không thể tải lịch sử đơn hàng: {exc}"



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
@import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800;900&display=swap');

html, body, [class*="css"] {
    font-family: 'Be Vietnam Pro', sans-serif;
    color: #261812;
}

/* Nền có chiều sâu ấm, bớt đơn sắc */
.stApp {
    background-color: #FDF6EC;
    background-image:
        radial-gradient(circle at 12% 8%, rgba(217, 83, 47, 0.08) 0%, transparent 38%),
        radial-gradient(circle at 88% 18%, rgba(180, 120, 55, 0.08) 0%, transparent 40%),
        radial-gradient(rgba(158, 42, 28, 0.06) 1px, transparent 1px);
    background-size: 100% 100%, 100% 100%, 24px 24px;
    color: #261812;
}

/* Banner to, ảnh tô mì rõ nét + viền vintage nhẹ */
.main-title {
    position: relative;
    min-height: 290px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    background:
        linear-gradient(180deg, rgba(28, 9, 6, 0.42) 0%, rgba(74, 18, 12, 0.62) 55%, rgba(28, 9, 6, 0.78) 100%),
        url("https://images.unsplash.com/photo-1617093727343-374698b1b08d?auto=format&fit=crop&w=1800&q=85") center 48% / cover no-repeat;
    padding: 48px 32px;
    border-radius: 22px;
    color: #FFFFFF;
    text-align: center;
    margin-bottom: 26px;
    border: 2px solid rgba(255, 224, 194, 0.55);
    box-shadow: 0 14px 32px rgba(66, 24, 14, 0.24);
    overflow: hidden;
}

.main-title::before {
    content: "";
    position: absolute;
    inset: 10px;
    border: 1px dashed rgba(255, 236, 214, 0.38);
    border-radius: 16px;
    pointer-events: none;
}

.main-title .badge {
    display: inline-block;
    background: rgba(158, 42, 28, 0.85);
    border: 1px solid rgba(255, 228, 198, 0.6);
    color: #FFF6EC !important;
    -webkit-text-fill-color: #FFF6EC !important;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1.6px;
    text-transform: uppercase;
    padding: 5px 14px;
    border-radius: 999px;
    margin-bottom: 12px;
}

.main-title h1 {
    font-size: 54px;
    font-weight: 900;
    line-height: 1.12;
    margin: 0 0 10px 0;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    text-shadow: 0 4px 18px rgba(0, 0, 0, 0.75);
}

.main-title p {
    font-size: 17px;
    font-weight: 600;
    margin: 3px 0;
    color: #FFF8F2 !important;
    -webkit-text-fill-color: #FFF8F2 !important;
    text-shadow: 0 2px 10px rgba(0, 0, 0, 0.75);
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

/* Ô nhập liệu, selectbox, multiselect, number_input sáng đồng bộ */
div[data-baseweb="select"] > div,
div[data-baseweb="input"] > div,
div[data-testid="stTextInput"] > div > div,
div[data-testid="stNumberInput"] input {
    background-color: #FFFFFF !important;
    color: #261812 !important;
    border-color: #D8BE9F !important;
    border-radius: 10px !important;
}

div[data-baseweb="select"] span,
div[data-baseweb="input"] input,
div[data-testid="stTextInput"] input,
div[data-testid="stNumberInput"] input {
    color: #261812 !important;
    -webkit-text-fill-color: #261812 !important;
}

div[data-baseweb="input"] input::placeholder,
div[data-testid="stTextInput"] input::placeholder {
    color: #8E766B !important;
    -webkit-text-fill-color: #8E766B !important;
}

div[data-baseweb="select"] svg {
    fill: #261812 !important;
}

/* Tag trong multiselect */
span[data-baseweb="tag"] {
    background-color: #FCE9DF !important;
    color: #9E2A1C !important;
    border: 1px solid #E5B9A4 !important;
}

span[data-baseweb="tag"] span,
span[data-baseweb="tag"] svg {
    color: #9E2A1C !important;
    fill: #9E2A1C !important;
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

/* Khung tùy chọn món */
.customizer-box {
    background: rgba(255, 255, 255, 0.96);
    border: 1px solid #E5CCB0;
    border-radius: 16px;
    padding: 18px 20px;
    margin-bottom: 18px;
    box-shadow: 0 6px 18px rgba(66, 35, 18, 0.06);
}

.price-preview {
    background: #FFF2E7;
    border-left: 4px solid #B33020;
    padding: 10px 14px;
    border-radius: 8px;
    font-size: 16px;
    font-weight: 700;
    color: #261812 !important;
    margin: 6px 0;
}

.total-preview {
    font-size: 20px;
    font-weight: 800;
    color: #B33020 !important;
    margin: 8px 0 14px 0;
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
    -webkit-text-fill-color: #FFEAE2 !important;
}

.total h2 {
    margin: 0;
    font-size: 30px;
    font-weight: 800;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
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

@media (max-width: 768px) {
    .main-title {
        min-height: 220px;
        padding: 32px 18px;
    }
    .main-title h1 {
        font-size: 34px;
    }
}
</style>
""", unsafe_allow_html=True)

# ==============================
# DỮ LIỆU THỰC ĐƠN & TÙY CHỌN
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

SIZE_EXTRA = {
    "Nhỏ (S)": 0,
    "Vừa (M)": 5000,
    "Lớn (L)": 12000
}

SPICE_LEVELS = ["Không cay", "Cay nhẹ", "Cay vừa", "Cay nhiều"]

TOPPING_PRICES = {
    "Trứng lòng đào": 10000,
    "Bò viên thêm": 15000,
    "Hải sản thêm": 20000,
    "Thêm mì": 10000,
    "Hành phi & rau": 5000
}

# ==============================
# KHỞI TẠO SESSION
# ==============================

if "cart" not in st.session_state:
    st.session_state.cart = []

if "receipt" not in st.session_state:
    st.session_state.receipt = None

if "orders" not in st.session_state:
    st.session_state.orders = []

if "custom_reset" not in st.session_state:
    st.session_state.custom_reset = 0

if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = [
        {
            "role": "assistant",
            "content": "Xin chào! Tôi là trợ lý ảo của **MÌ NGON NHƯ CHỦ**. Bạn cần gợi ý món, chọn size/topping, tính combo hay kiểm tra hóa đơn?"
        }
    ]


def money(value: int | float) -> str:
    return f"{value:,.0f} VNĐ".replace(",", ".")


def format_option_summary(entry: dict) -> str:
    parts = [entry["size"], f"Cay: {entry['spice']}"]
    if entry["toppings"]:
        parts.append("Topping: " + ", ".join(entry["toppings"]))
    if entry["note"]:
        parts.append(f"Ghi chú: {entry['note']}")
    return " | ".join(parts)


def add_customized_to_cart(
    item: dict,
    size: str,
    spice: str,
    toppings: list[str],
    note: str,
    quantity: int
):
    qty = max(1, int(quantity))
    is_drink = item["category"] == "Đồ uống"
    effective_size = size if not is_drink else "Chuẩn"
    effective_spice = spice if not is_drink else "Không cay"
    effective_toppings = sorted(toppings) if not is_drink else []
    clean_note = note.strip()

    size_fee = 0 if is_drink else SIZE_EXTRA.get(size, 0)
    topping_fee = 0 if is_drink else sum(TOPPING_PRICES.get(t, 0) for t in effective_toppings)
    unit_price = item["price"] + size_fee + topping_fee

    for existing in st.session_state.cart:
        if (
            existing["id"] == item["id"]
            and existing["size"] == effective_size
            and existing["spice"] == effective_spice
            and existing["toppings"] == effective_toppings
            and existing["note"] == clean_note
        ):
            existing["quantity"] += qty
            st.session_state.custom_reset += 1
            st.toast(f"Đã cộng thêm {qty} x {item['name']} vào hóa đơn!")
            return

    st.session_state.cart.append({
        "id": item["id"],
        "name": item["name"],
        "category": item["category"],
        "size": effective_size,
        "spice": effective_spice,
        "toppings": effective_toppings,
        "note": clean_note,
        "unit_price": unit_price,
        "quantity": qty
    })
    st.session_state.custom_reset += 1
    st.toast(f"Đã thêm {qty} x {item['name']} vào hóa đơn!")


def add_quick_to_cart(item: dict, quantity: int):
    add_customized_to_cart(
        item=item,
        size="Nhỏ (S)",
        spice="Cay vừa",
        toppings=[],
        note="",
        quantity=quantity
    )
    reset_key = f"qty_reset_{item['id']}"
    st.session_state[reset_key] = st.session_state.get(reset_key, 0) + 1


def build_restaurant_context(table_num: str, cust_name: str, pay_method: str) -> str:
    menu_lines = [
        f"- #{m['id']} {m['name']} ({m['category']}): {money(m['price'])}"
        for m in MENU
    ]
    size_lines = [f"- {k}: +{money(v)}" for k, v in SIZE_EXTRA.items()]
    topping_lines = [f"- {k}: +{money(v)}" for k, v in TOPPING_PRICES.items()]

    if st.session_state.cart:
        cart_lines = []
        cart_sum = 0
        for entry in st.session_state.cart:
            line_total = entry["unit_price"] * entry["quantity"]
            cart_sum += line_total
            cart_lines.append(
                f"- {entry['name']} x{entry['quantity']} ({format_option_summary(entry)}) = {money(line_total)}"
            )
        cart_summary = "\n".join(cart_lines) + f"\nTổng hóa đơn tạm tính: {money(cart_sum)}"
    else:
        cart_summary = "Hóa đơn hiện đang trống."

    receipt_summary = "Chưa có hóa đơn thanh toán nào gần đây."
    if st.session_state.receipt:
        r = st.session_state.receipt
        receipt_summary = (
            f"Mã {r['code']}, {r['table']}, Khách: {r['customer']}, "
            f"Thanh toán: {r['payment']}, Tổng: {money(r['total'])}"
        )

    return f"""
Bạn là trợ lý chăm sóc khách hàng và hỗ trợ nhân viên cho quán ăn "MÌ NGON NHƯ CHỦ".
Hãy trả lời ngắn gọn, thân thiện, rõ ràng bằng tiếng Việt. Chỉ dùng giá và món có trong thực đơn dưới đây.

THỰC ĐƠN HIỆN TẠI:
{chr(10).join(menu_lines)}

PHỤ THU SIZE:
{chr(10).join(size_lines)}

TOPPING THÊM:
{chr(10).join(topping_lines)}

THÔNG TIN ĐƠN ĐANG CHỌN:
- Bàn: {table_num}
- Khách hàng: {cust_name.strip() or "Khách lẻ"}
- Phương thức thanh toán: {pay_method}

HÓA ĐƠN TẠM TÍNH:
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
    <div class="badge">Quán Mì Gia Truyền • TP. Hồ Chí Minh</div>
    <h1>🍜 MÌ NGON NHƯ CHỦ</h1>
    <p>Ngon từng sợi mì - Trọn vị yêu thương</p>
    <p>HỆ THỐNG QUẢN LÝ ĐƠN HÀNG & THANH TOÁN</p>
</div>
""", unsafe_allow_html=True)

# ==============================
# THÔNG TIN KHÁCH HÀNG
# ==============================

st.markdown('<div class="section-title">📋 Thông tin đơn hàng</div>', unsafe_allow_html=True)


supabase_client = get_supabase_client()
if supabase_client is not None:
    st.success("☁️ Supabase đã kết nối – hóa đơn sẽ được lưu trực tuyến.")
else:
    st.warning(
        "⚠️ Supabase chưa được cấu hình. Hãy thêm SUPABASE_URL và "
        "SUPABASE_SERVICE_ROLE_KEY vào secrets để bật chức năng lưu đơn hàng."
    )


c1, c2, c3 = st.columns(3)

with c1:
    table_number = st.selectbox("Chọn bàn", [f"Bàn {i}" for i in range(1, 21)])

with c2:
    customer_name = st.text_input("Tên khách hàng", placeholder="Nhập tên khách hàng...")

with c3:
    payment_method = st.selectbox("Phương thức thanh toán", ["Tiền mặt", "Chuyển khoản"])

st.divider()

# ==============================
# BỐ CỤC CHÍNH: ĐẶT MÓN + HÓA ĐƠN (TRÁI) & CHATBOT GEMINI (PHẢI)
# ==============================

main_col, chat_col = st.columns([2.2, 1.0], gap="large")

with main_col:
    # --- CHỌN MÓN & TÙY CHỌN ---
    st.markdown('<div class="section-title">🎛️ Chọn món & Tùy chọn</div>', unsafe_allow_html=True)
    r_tag = st.session_state.custom_reset

    st.markdown('<div class="customizer-box">', unsafe_allow_html=True)
    opt_c1, opt_c2 = st.columns([2.2, 1.0])

    with opt_c1:
        selected_dish_name = st.selectbox(
            "Loại món:",
            [m["name"] for m in MENU],
            key=f"opt_dish_{r_tag}"
        )
    with opt_c2:
        opt_qty = st.number_input(
            "Số lượng:",
            min_value=1,
            max_value=50,
            value=1,
            step=1,
            key=f"opt_qty_{r_tag}"
        )

    selected_dish = next(m for m in MENU if m["name"] == selected_dish_name)
    is_drink = selected_dish["category"] == "Đồ uống"

    opt_s1, opt_s2, opt_s3 = st.columns(3)
    with opt_s1:
        opt_size = st.selectbox(
            "Size:",
            list(SIZE_EXTRA.keys()),
            disabled=is_drink,
            key=f"opt_size_{r_tag}"
        )
    with opt_s2:
        opt_spice = st.selectbox(
            "Mức cay:",
            SPICE_LEVELS,
            index=2,
            disabled=is_drink,
            key=f"opt_spice_{r_tag}"
        )
    with opt_s3:
        opt_note = st.text_input(
            "Ghi chú:",
            placeholder="Ví dụ: ít hành, thêm nước...",
            key=f"opt_note_{r_tag}"
        )

    opt_toppings = st.multiselect(
        "Loại Topping:",
        options=list(TOPPING_PRICES.keys()),
        format_func=lambda t: f"{t} (+{money(TOPPING_PRICES[t])})",
        disabled=is_drink,
        key=f"opt_toppings_{r_tag}"
    )

    unit_price_preview = selected_dish["price"] + (
        0 if is_drink else SIZE_EXTRA[opt_size] + sum(TOPPING_PRICES[t] for t in opt_toppings)
    )
    line_total_preview = unit_price_preview * opt_qty

    st.markdown(
        f'<div class="price-preview">💡 Đơn giá 1 phần: {money(unit_price_preview)}</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        f'<div class="total-preview">Thành tiền: {money(line_total_preview)}</div>',
        unsafe_allow_html=True
    )

    if st.button("➕ THÊM VÀO HÓA ĐƠN", key="add_customized_btn", use_container_width=True):
        add_customized_to_cart(
            item=selected_dish,
            size=opt_size,
            spice=opt_spice,
            toppings=opt_toppings,
            note=opt_note,
            quantity=opt_qty
        )
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

    # --- THỰC ĐƠN NHANH ---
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

                reset_key = f"qty_reset_{item['id']}"
                if reset_key not in st.session_state:
                    st.session_state[reset_key] = 0

                qty_key = f"qty_{item['id']}_{st.session_state[reset_key]}"
                quantity = st.number_input(
                    "Số lượng",
                    min_value=1,
                    max_value=50,
                    value=1,
                    step=1,
                    key=qty_key
                )

                if st.button("➕ Thêm vào giỏ", key=f"add_{item['id']}", use_container_width=True):
                    add_quick_to_cart(item, quantity)
                    st.rerun()

                st.markdown('</div>', unsafe_allow_html=True)

    st.divider()

    # ==============================
    # GIỎ HÀNG / HÓA ĐƠN TẠM TÍNH
    # ==============================

    st.markdown('<div class="section-title">🛒 Giỏ hàng của bạn</div>', unsafe_allow_html=True)

    if not st.session_state.cart:
        st.info("Giỏ hàng hiện đang trống. Vui lòng chọn món ăn!")
    else:
        subtotal = 0

        for idx, entry in enumerate(list(st.session_state.cart)):
            col1, col2, col3, col4 = st.columns([3.5, 1.8, 1.8, 0.9])

            with col1:
                st.write(f"**{entry['name']}**")
                st.caption(format_option_summary(entry))

            with col2:
                st.write(money(entry["unit_price"]))

            with col3:
                new_quantity = st.number_input(
                    "SL",
                    min_value=1,
                    max_value=50,
                    value=entry["quantity"],
                    key=f"cart_qty_{idx}_{entry['id']}"
                )
                st.session_state.cart[idx]["quantity"] = new_quantity

            with col4:
                if st.button("🗑️", key=f"delete_{idx}_{entry['id']}"):
                    st.session_state.cart.pop(idx)
                    st.rerun()

            item_total = entry["unit_price"] * st.session_state.cart[idx]["quantity"]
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
            st.session_state.cart = []
            st.rerun()

        if checkout:
            if get_supabase_client() is None:
                st.error(
                    "Chưa thể thanh toán vì ứng dụng chưa kết nối Supabase. "
                    "Vui lòng cấu hình thông tin kết nối rồi thử lại."
                )
            else:
                receipt_items = [
                    {
                        "name": entry["name"],
                        "options": format_option_summary(entry),
                        "price": entry["unit_price"],
                        "quantity": entry["quantity"],
                        "total": entry["unit_price"] * entry["quantity"]
                    }
                    for entry in st.session_state.cart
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

                saved, save_message = save_order_to_supabase(receipt_data)
                if saved:
                    st.session_state.receipt = receipt_data
                    st.session_state.orders.append(receipt_data)
                    st.session_state.cart = []
                    st.success(save_message)
                    st.rerun()
                else:
                    st.error(save_message)
                    st.warning(
                        "Giỏ hàng vẫn được giữ nguyên. Bạn có thể thử thanh toán lại "
                        "sau khi kiểm tra kết nối Supabase."
                    )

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
            "Tùy chọn": item["options"],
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
            <td><b>{html.escape(item['name'])}</b><br><small>{html.escape(item['options'])}</small></td>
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
# ==============================
# LỊCH SỬ ĐƠN HÀNG TỪ SUPABASE
# ==============================

st.divider()
st.markdown('<div class="section-title">📚 Lịch sử đơn hàng đã lưu</div>', unsafe_allow_html=True)

if st.button("🔄 Tải lại lịch sử đơn hàng", key="refresh_supabase_history"):
    history_data, history_error = get_order_history()
    st.session_state.supabase_order_history = history_data
    st.session_state.supabase_order_history_error = history_error

if "supabase_order_history" not in st.session_state:
    history_data, history_error = get_order_history()
    st.session_state.supabase_order_history = history_data
    st.session_state.supabase_order_history_error = history_error

history_data = st.session_state.get("supabase_order_history", [])
history_error = st.session_state.get("supabase_order_history_error")

if history_error:
    st.info(history_error)
elif not history_data:
    st.info("Chưa có đơn hàng nào được lưu trên Supabase.")
else:
    history_df = pd.DataFrame([
        {
            "Mã hóa đơn": row.get("order_code", ""),
            "Thời gian": row.get("order_time") or row.get("created_at", ""),
            "Khách hàng": row.get("customer_name", ""),
            "Bàn": row.get("table_number", ""),
            "Thanh toán": row.get("payment_method", ""),
            "Tổng tiền": money(row.get("total", 0)),
        }
        for row in history_data
    ])
    st.dataframe(history_df, use_container_width=True, hide_index=True)

    with st.expander("🔎 Xem chi tiết một hóa đơn đã lưu"):
        order_codes = [row.get("order_code", "") for row in history_data if row.get("order_code")]
        if order_codes:
            selected_order_code = st.selectbox(
                "Chọn mã hóa đơn", order_codes, key="history_order_detail_select"
            )
            selected_order = next(
                row for row in history_data if row.get("order_code") == selected_order_code
            )
            st.write(f"**Khách hàng:** {selected_order.get('customer_name', 'Khách lẻ')}")
            st.write(f"**Bàn:** {selected_order.get('table_number', '')}")
            st.write(f"**Phương thức thanh toán:** {selected_order.get('payment_method', '')}")

            saved_items = selected_order.get("items") or []
            if saved_items:
                detail_df = pd.DataFrame([
                    {
                        "Tên món": item.get("name", ""),
                        "Tùy chọn": item.get("options", ""),
                        "Đơn giá": money(item.get("price", 0)),
                        "Số lượng": item.get("quantity", 0),
                        "Thành tiền": money(item.get("total", 0)),
                    }
                    for item in saved_items
                ])
                st.dataframe(detail_df, use_container_width=True, hide_index=True)

            st.markdown(
                f'<div class="total"><p>TỔNG CỘNG</p>'
                f'<h2>{money(selected_order.get("total", 0))}</h2></div>',
                unsafe_allow_html=True
            )

# FOOTER
# ==============================

st.divider()

st.markdown("""
<div style="text-align:center;color:#6E554A;padding:15px;font-weight:500;">
    © 2026 MÌ NGON NHƯ CHỦ | HỆ THỐNG QUẢN LÝ NHÀ HÀNG
</div>
""", unsafe_allow_html=True)

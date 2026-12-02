        st.number_input("Phí dịch vụ (đ)", min_value=0, step=1000, key="service")
        result = totals()
        st.markdown(f"**Tạm tính** <span style='float:right'>{money(result['subtotal'])}</span>", unsafe_allow_html=True)
        st.markdown(f"**Giảm giá** <span style='float:right'>-{money(result['discount_amount'])}</span>", unsafe_allow_html=True)
        st.markdown(f"**VAT** <span style='float:right'>{money(result['vat_amount'])}</span>", unsafe_allow_html=True)
        st.markdown(f"**Phí dịch vụ** <span style='float:right'>{money(result['service'])}</span>", unsafe_allow_html=True)
        st.markdown(f"<div style='border-top:1px solid #ddd;padding-top:12px;font-size:20px;font-weight:800;color:#a84427'>TỔNG TIỀN <span style='float:right'>{money(result['total'])}</span></div>", unsafe_allow_html=True)
        st.text_input("Ghi chú đơn hàng", key="note", placeholder="Không hành, ít cay...")
        st.selectbox("Phương thức thanh toán", ["Tiền mặt", "Chuyển khoản", "Thẻ ngân hàng"], key="payment")
        st.write("")
        btn1, btn2 = st.columns(2)
        with btn1:
            if st.button("🧹 Xóa giỏ", use_container_width=True):
                st.session_state.cart = {}
                st.rerun()
        with btn2:
            if st.button("💳 Thanh toán", type="primary", use_container_width=True):
                if not st.session_state.cart:
                    st.warning("Vui lòng chọn ít nhất một món.")
                else:
                    order = make_snapshot()
                    st.session_state.orders.insert(0, order)
                    st.session_state.order_no += 1
                    st.session_state.last_paid = order
                    new_order()
                    st.success(f"Thanh toán thành công! {order['code']} · {money(order['total'])}")
                    st.rerun()

        if st.button("🖨️ In bill / Xem trước", use_container_width=True):
            if not st.session_state.cart:
                st.warning("Vui lòng chọn món trước khi xem hóa đơn.")
            else:
                st.session_state.preview_order = make_snapshot()
                st.rerun()

# -------------------- PREVIEW SCREEN --------------------
if st.session_state.preview_order:
    order = st.session_state.preview_order
    st.markdown("---")
    st.subheader("👀 Xem trước hóa đơn")
    st.caption("Vui lòng kiểm tra kỹ thông tin trước khi xác nhận in. Bạn có thể quay lại chỉnh sửa đơn hàng.")
    st.markdown(receipt_html(order), unsafe_allow_html=True)
    p1, p2 = st.columns(2)
    with p1:
        if st.button("← Quay lại chỉnh sửa", use_container_width=True):
            st.session_state.preview_order = None
            st.rerun()
    with p2:
        if st.button("🖨️ Xác nhận in", type="primary", use_container_width=True):
            st.session_state.show_print = True
            st.rerun()
    if st.session_state.get("show_print"):
        st.info("Hóa đơn đã sẵn sàng. Nhấn nút bên dưới để mở hộp thoại in.")
        print_component(order)
        if st.button("Đóng màn hình xem trước"):
            st.session_state.preview_order = None
            st.session_state.show_print = False
            st.rerun()

# -------------------- HISTORY --------------------
with tab_history:
    st.subheader("Lịch sử đơn hàng đã thanh toán")
    if not st.session_state.orders:
        st.info("Chưa có đơn hàng nào được thanh toán.")
    else:
        for order in st.session_state.orders:
            with st.expander(f"{order['code']} · {order['date']} · {money(order['total'])}"):
                st.write(f"Bàn: {order['table'] or 'Mang đi'} | Khách: {order['customer'] or 'Khách lẻ'}")
                for item in order["items"]:
                    st.write(f"- {item['name']} × {item['qty']} = {money(item['price']*item['qty'])}")
                st.write(f"Phương thức: {order['payment']}")
                st.write(f"Ghi chú: {order['note'] or 'Không có'}")
                if st.button("Xem / in lại bill", key=f"reprint_{order['code']}"):
                    st.session_state.preview_order = order
                    st.session_state.show_print = False
                    st.rerun()

# -------------------- MENU MANAGEMENT --------------------
with tab_menu:
    st.subheader("Quản lý thực đơn")
    st.caption("Bạn có thể thêm món mới hoặc chỉnh sửa giá trong danh sách bên dưới.")
    with st.form("add_dish_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        name = c1.text_input("Tên món")
        category = c2.selectbox("Danh mục", ["Mì nước", "Mì trộn", "Ăn thêm", "Nước uống"])
        c3, c4, c5 = st.columns(3)
        price = c3.number_input("Giá tiền (đ)", min_value=0, step=1000)
        emoji = c4.text_input("Biểu tượng", value="🍜", max_chars=5)
        desc = c5.text_input("Mô tả ngắn")
        submitted = st.form_submit_button("＋ Thêm món vào thực đơn")
        if submitted:
            if not name.strip() or price <= 0:
                st.error("Vui lòng nhập tên món và giá lớn hơn 0.")
            else:
                new_id = max([d["id"] for d in st.session_state.menu], default=0) + 1
                st.session_state.menu.append({"id": new_id, "name": name.strip(), "category": category,
                                              "price": int(price), "emoji": emoji or "🍜", "desc": desc})
                st.success("Đã thêm món vào thực đơn.")
                st.rerun()

    for dish in st.session_state.menu:
        with st.expander(f"{dish['emoji']} {dish['name']} · {money(dish['price'])}"):
            with st.form(f"edit_{dish['id']}"):
                a, b, c = st.columns(3)
                edit_name = a.text_input("Tên món", value=dish["name"])
                edit_price = b.number_input("Giá (đ)", min_value=0, value=int(dish["price"]), step=1000)
                edit_emoji = c.text_input("Biểu tượng", value=dish["emoji"])
                edit_desc = st.text_input("Mô tả", value=dish["desc"])
                if st.form_submit_button("Lưu thay đổi"):
                    dish.update(name=edit_name.strip(), price=int(edit_price), emoji=edit_emoji, desc=edit_desc)
                    st.success("Đã cập nhật món.")
                    st.rerun()
            if st.button("Xóa món khỏi thực đơn", key=f"delete_dish_{dish['id']}"):
                st.session_state.menu = [d for d in st.session_state.menu if d["id"] != dish["id"]]
                st.rerun()

st.markdown("<div style='text-align:center;color:#8a8178;font-size:12px;padding:25px'>MÌ HOUSE POS · HỆ THỐNG QUẢN LÝ ĐƠN HÀNG</div>", unsafe_allow_html=True)

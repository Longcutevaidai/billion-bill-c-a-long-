        price = c3.number_input("Giá bán (VNĐ)", min_value=0, step=1000, value=15000)
        image_url = c4.text_input("Link hình ảnh (không bắt buộc)", placeholder="https://...")
        submitted = st.form_submit_button("Thêm vào thực đơn", type="primary")
        if submitted:
            if not name.strip():
                st.error("Vui lòng nhập tên món.")
            elif price <= 0:
                st.error("Giá món phải lớn hơn 0.")
            else:
                with get_conn() as conn:
                    conn.execute(
                        "INSERT INTO menu(name, category, price, image_url, active) VALUES (?, ?, ?, ?, 1)",
                        (name.strip(), category, int(price), image_url.strip())
                    )
                    conn.commit()
                st.success("Đã thêm món vào thực đơn.")
                st.rerun()

    st.markdown('<div class="section-title">📋 Danh sách thực đơn</div>', unsafe_allow_html=True)
    all_items = get_menu(active_only=False)
    for item in all_items:
        with st.container(border=True):
            c1, c2, c3, c4, c5 = st.columns([2.2, 1, 1.2, 1, 0.8])
            c1.write(f"**{item['name']}**")
            c2.write(item["category"])
            c3.write(money(item["price"]))
            c4.write("Đang bán" if item["active"] else "Ngừng bán")
            if c5.button("Sửa", key=f"edit_{item['id']}"):
                st.session_state[f"editing_{item['id']}"] = not st.session_state.get(f"editing_{item['id']}", False)
                st.rerun()
        if st.session_state.get(f"editing_{item['id']}", False):
            with st.form(f"edit_form_{item['id']}"):
                new_name = st.text_input("Tên món", value=item["name"], key=f"n_{item['id']}")
                new_category = st.selectbox(
                    "Danh mục", ["Mì", "Topping", "Nước", "Khác"],
                    index=["Mì", "Topping", "Nước", "Khác"].index(item["category"])
                    if item["category"] in ["Mì", "Topping", "Nước", "Khác"] else 3,
                    key=f"c_{item['id']}"
                )
                new_price = st.number_input("Giá", min_value=0, value=int(item["price"]), step=1000, key=f"p_{item['id']}")
                new_image = st.text_input("Link hình ảnh", value=item["image_url"], key=f"i_{item['id']}")
                active = st.checkbox("Đang kinh doanh", value=bool(item["active"]), key=f"a_{item['id']}")
                save = st.form_submit_button("Lưu thay đổi")
                if save:
                    with get_conn() as conn:
                        conn.execute(
                            "UPDATE menu SET name=?, category=?, price=?, image_url=?, active=? WHERE id=?",
                            (new_name.strip(), new_category, int(new_price), new_image.strip(), int(active), item["id"])
                        )
                        conn.commit()
                    st.success("Đã cập nhật món.")
                    st.rerun()

# ------------------------- Invoice history -------------------------

elif page == "📚 Lịch sử hóa đơn":
    st.markdown('<div class="section-title">📚 Lịch sử thanh toán</div>', unsafe_allow_html=True)
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM invoices ORDER BY id DESC LIMIT 300").fetchall()
    if not rows:
        st.info("Chưa có hóa đơn nào được lưu.")
    else:
        search = st.text_input("Tìm theo mã hóa đơn hoặc tên khách")
        filtered_rows = [
            dict(r) for r in rows
            if search.lower() in (r["invoice_code"] + " " + (r["customer"] or "")).lower()
        ]
        st.caption(f"Có {len(filtered_rows)} hóa đơn phù hợp.")
        for row in filtered_rows:
            with st.expander(f"{row['invoice_code']} · {row['created_at']} · {money(row['total'])}"):
                st.write(f"**Khách:** {row['customer'] or 'Khách lẻ'}")
                st.write(f"**Bàn:** {row['table_no'] or 'Không ghi'}")
                st.write(f"**Thanh toán:** {row['payment']}")
                items = json.loads(row["items_json"])
                data = [
                    {"Món": i["name"], "SL": i["qty"], "Đơn giá": money(i["price"]),
                     "Thành tiền": money(i["price"] * i["qty"])}
                    for i in items
                ]
                st.dataframe(data, use_container_width=True, hide_index=True)
                st.write(f"**Tạm tính:** {money(row['subtotal'])}")
                st.write(f"**Giảm giá:** {money(row['discount'])}")
                st.markdown(f"### Tổng: :orange[{money(row['total'])}]")
                invoice = {
                    "code": row["invoice_code"], "created_at": row["created_at"],
                    "customer": row["customer"], "table_no": row["table_no"],
                    "payment": row["payment"], "subtotal": row["subtotal"],
                    "discount": row["discount"], "total": row["total"], "items": items
                }
                st.download_button(
                    "⬇️ Tải lại PDF",
                    data=create_pdf(invoice),
                    file_name=f"{row['invoice_code']}.pdf",
                    mime="application/pdf",
                    key=f"pdf_{row['id']}"
                )

st.markdown(
    f"<div style='text-align:center;color:{MUTED};padding:25px 0 8px 0;font-size:12px'>"
    "NOODLE BILL · Made with Streamlit</div>",
    unsafe_allow_html=True,
)


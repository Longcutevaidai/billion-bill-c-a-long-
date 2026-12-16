            "Đơn giá": money(item["price"]),
            "Số lượng": item["quantity"],
            "Thành tiền": money(item["total"]),
        }
        for item in receipt["items"]
    ]
    st.dataframe(
        pd.DataFrame(bill_data),
        use_container_width=True,
        hide_index=True,
    )

    st.markdown(
        f"""
        <div class="total">
            <p>TỔNG CỘNG</p>
            <h2>{money(receipt['total'])}</h2>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="text-align:center; padding:15px;">
            <b>Cảm ơn quý khách đã ghé MÌ NGON NHƯ CHỦ!</b><br>
            Hẹn gặp lại quý khách ❤️
        </div>
        """,
        unsafe_allow_html=True,
    )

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
                    <th>Tên món</th><th>Đơn giá</th><th>SL</th><th>Thành tiền</th>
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
    components.html(print_html, height=120, scrolling=False)

    if st.button("➕ TẠO ĐƠN HÀNG MỚI", use_container_width=True):
        st.session_state.receipt = None
        st.rerun()


# =========================================================
# CHATBOT - ĐẶT Ở CUỐI TRANG
# =========================================================
st.divider()
render_chatbot()


# =========================================================
# FOOTER
# =========================================================
st.divider()
st.markdown(
    """
    <div style="text-align:center;color:#997D68;padding:15px;">
        © 2026 MÌ NGON NHƯ CHỦ | HỆ THỐNG QUẢN LÝ NHÀ HÀNG
    </div>
    """,
    unsafe_allow_html=True,
)

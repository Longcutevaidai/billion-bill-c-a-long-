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

/* Header có ảnh lồng + lớp phủ giữ chữ trắng sắc nét */
.main-title {
    position: relative;
    background:
        linear-gradient(120deg, rgba(62, 14, 10, 0.80), rgba(158, 42, 28, 0.68)),
        url("https://images.unsplash.com/photo-1569718212165-3a8278d5f624?auto=format&fit=crop&w=1600&q=80") center / cover no-repeat;
    padding: 40px 28px;
    border-radius: 18px;
    color: #FFFFFF;
    text-align: center;
    margin-bottom: 24px;
    border: 1px solid rgba(255, 232, 214, 0.35);
    box-shadow: 0 10px 26px rgba(66, 24, 14, 0.22);
    overflow: hidden;
}

.main-title h1 {
    font-size: 38px;
    font-weight: 800;
    margin: 0 0 8px 0;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    text-shadow: 0 3px 12px rgba(0, 0, 0, 0.55);
}

.main-title p {
    font-size: 15px;
    margin: 3px 0;
    color: #FFF6EE !important;
    -webkit-text-fill-color: #FFF6EE !important;
    text-shadow: 0 2px 8px rgba(0, 0, 0, 0.55);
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

/* Ô nhập liệu, selectbox, multiselect, number_input */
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
    background: #FFFFFF;
    border: 1px solid #EAD6C0;
    border-radius: 16px;
    padding: 18px 20px;
    margin-bottom: 18px;
    box-shadow: 0 4px 14px rgba(66, 35, 18, 0.05);

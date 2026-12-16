import os
import html
from datetime import datetime

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from google import genai
from google.genai import types


# =========================================================
# CẤU HÌNH WEBSITE
# =========================================================
st.set_page_config(
    page_title="MÌ NGON NHƯ CHỦ",
    page_icon="🍜",
    layout="wide",
)

GEMINI_MODEL = "gemini-3.8-flash"


# =========================================================
# CSS GIAO DIỆN
# =========================================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Be Vietnam Pro', sans-serif;
    }
    .stApp { background-color: #FFF9F0; }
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
    .main-title p { font-size: 15px; margin-bottom: 0; }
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
    .total {
        background: #A83224;
        color: white;
        padding: 20px;
        border-radius: 14px;
        text-align: center;
    }
    .total h2 { margin: 0; }
    .receipt {
        background: white;
        padding: 25px;
        border: 2px dashed #B73525;
        border-radius: 12px;
        color: #333;
    }
    .receipt h2 { text-align: center; color: #A83224; }
    hr { border-color: #E8D7C6; }

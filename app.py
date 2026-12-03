import streamlit as st
import re, io, json, base64, time
from pathlib import Path
from urllib.parse import urlparse
import streamlit.components.v1 as components
from audio_recorder_streamlit import audio_recorder
import speech_recognition as sr
from PIL import Image
from google import genai

st.set_page_config(page_title="أمان", page_icon="🛡️", layout="wide")
BASE = Path(__file__).resolve().parent
LOGO = BASE / "logo.png"
WARNING = BASE / "warning.mp3"

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&display=swap');
:root{--cyan:#43d9ed;--navy:#061426;--panel:#0d2948;--line:rgba(67,217,237,.3)}
html,body,[class*="css"]{font-family:'Cairo',sans-serif!important}
.stApp{background:radial-gradient(circle at 80% 5%,#12395a 0%,transparent 30%),linear-gradient(135deg,#040d1c,#081b34 55%,#061426);color:#edf8ff}
[data-testid="stAppViewContainer"]>.main{direction:rtl}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#07172c,#0b2340)!important;border-left:1px solid var(--line)}
[data-testid="stSidebar"] *{color:#edf8ff!important;font-family:'Cairo',sans-serif!important}
.block-container{max-width:1150px;padding-top:2rem!important}
h1,h2,h3,p,label,.stMarkdown{color:#edf8ff!important;text-align:right}
h1{font-weight:800!important;font-size:clamp(1.8rem,4vw,2.7rem)!important}
.hero,.panel,.stat{border:1px solid var(--line);border-radius:22px;background:linear-gradient(145deg,rgba(15,43,75,.96),rgba(7,25,47,.96));padding:23px;margin-bottom:17px;box-shadow:0 12px 35px #0003}
.hero{padding:30px}.kicker{color:var(--cyan);font-weight:700}.muted{color:#a9c2d8!important}
.brand{display:flex;align-items:center;justify-content:center;gap:12px;margin:8px auto 22px}
.brand img{width:72px;height:72px;object-fit:contain}.brand b{font-size:2rem;color:#fff}.brand small{display:block;color:#9fc8df;letter-spacing:2px}
.stat{text-align:center;min-height:110px}.stat strong{display:block;font-size:2rem;color:var(--cyan)}
.stTextInput input,.stTextArea textarea{background:#0a213c!important;color:#fff!important;border:1px solid #43d9ed88!important;border-radius:13px!important;text-align:right!important}
.stButton>button,.stDownloadButton>button{background:linear-gradient(100deg,#43d9ed,#19b9d0)!important;color:#041426!important;border:0!important;border-radius:13px!important;font-family:'Cairo',sans-serif!important;font-weight:800!important;min-height:46px}
.result{border-radius:22px;padding:25px;text-align:center;margin:15px 0;border:1px solid}
.safe{background:#10534166;border-color:#42d6a0}.medium{background:#69501866;border-color:#ffd166}.high{background:#69192b77;border-color:#ff6378}
#MainMenu,footer{visibility:hidden}
@media(max-width:700px){.block-container{padding:1rem .8rem!important}.hero{padding:20px}.brand img{width:58px;height:58px}}
</style>
""", unsafe_allow_html=True)

def brand():
    if LOGO.exists():
        enc=base64.b64encode(LOGO.read_bytes()).decode()
        st.markdown(f'<div class="brand"><img src="data:image/png;base64,{enc}"><div><b>أمان</b><small>AMAN • الحماية الرقمية</small></div></div>',unsafe_allow_html=True)
    else:
        st.markdown('<div class="brand"><b>🛡️ أمان</b></div>',unsafe_allow_html=True)

def hero(title,desc,kicker="حمايتك تبدأ بخطوة"):
    st.markdown(f'<div class="hero"><div class="kicker">{kicker}</div><h1>{title}</h1><p class="muted">{desc}</p></div>',unsafe_allow_html=True)

# Gemini: النموذج الأساسي ثم الاحتياطي
@st.cache_resource
def gemini_client():
    try:

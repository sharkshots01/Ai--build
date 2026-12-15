{\rtf1\ansi\ansicpg936\cocoartf2639
\cocoatextscaling0\cocoaplatform0{\fonttbl\f0\fswiss\fcharset0 Helvetica;\f1\fnil\fcharset134 PingFangSC-Regular;\f2\fnil\fcharset0 AppleColorEmoji;
}
{\colortbl;\red255\green255\blue255;}
{\*\expandedcolortbl;;}
\paperw11900\paperh16840\margl1440\margr1440\vieww13440\viewh7800\viewkind0
\pard\tx566\tx1133\tx1700\tx2267\tx2834\tx3401\tx3968\tx4535\tx5102\tx5669\tx6236\tx6803\pardirnatural\partightenfactor0

\f0\fs24 \cf0 import streamlit as st\
import pandas as pd\
import json\
from openai import OpenAI\
from pypdf import PdfReader\
\
st.set_page_config(page_title="AI 
\f1 \'d6\'c7\'c5\'e4\'d2\'ba
\f0  \'b7 
\f1 \'bf\'c6\'d1\'d0\'b6\'a8\'d6\'c6\'b9\'a4\'d7\'f7\'cc\'a8
\f0 ", page_icon="
\f2 \uc0\u55358 \u56810 
\f0 ", layout="centered")\
\
st.title("
\f2 \uc0\u55358 \u56810 
\f0  AI 
\f1 \'d6\'c7\'c5\'e4\'d2\'ba
\f0  \'b7 
\f1 \'c8\'ab\'c9\'fa\'c3\'fc\'d6\'dc\'c6\'da\'bf\'c6\'d1\'d0\'b9\'a4\'d7\'f7\'cc\'a8
\f0 ")\
st.caption("AI 
\f1 \'c5\'e4\'b7\'bd\'c9\'e8\'bc\'c6
\f0  \'b7 1L
\f1 \'c6\'f0\'b6\'a9
\f0 5
\f1 \'c8\'d5\'bd\'bb\'b8\'b6
\f0  \'b7 
\f1 \'b9\'fd\'b3\'cc\'b6\'af\'cc\'ac\'c1\'f7\'bc\'d3\'bc\'e0\'bf\'d8
\f0  \'b7 
\f1 \'d6\'d5\'b5\'e3\'b1\'ed\'d0\'cd\'c6\'c0\'b9\'c0\'b1\'d5\'bb\'b7
\f0 ")\
\
with st.sidebar:\
    st.header("
\f2 \uc0\u9881 \u65039 
\f0  
\f1 \'cf\'b5\'cd\'b3\'c9\'e8\'d6\'c3
\f0 ")\
    api_key = st.text_input("
\f1 \'b4\'f3\'c4\'a3\'d0\'cd
\f0  API Key
\f1 \'a3\'a8\'c1\'f4\'bf\'d5\'d4\'f2\'ca\'b9\'d3\'c3\'c3\'e2
\f0 Key
\f1 \'d1\'dd\'ca\'be\'c4\'a3\'ca\'bd\'a3\'a9
\f0 ", type="password")\
    base_url = st.text_input("API Base URL", value="https://deepseek.com")\
    model_name = st.text_input("
\f1 \'c4\'a3\'d0\'cd\'c3\'fb\'b3\'c6
\f0 ", value="deepseek-chat")\
    st.divider()\
    st.info("
\f2 \uc0\u55357 \u56481 
\f0  **
\f1 \'d1\'dd\'ca\'be\'cc\'e1\'ca\'be
\f0 **
\f1 \'a3\'ba\'ce\'de\'d0\'e8\'c5\'e4\'d6\'c3
\f0  API Key 
\f1 \'d2\'b2\'bf\'c9\'cd\'ea\'d5\'fb\'cc\'e5\'d1\'e9\'cb\'c4\'b4\'f3\'c4\'a3\'bf\'e9\'a3\'a8\'c4\'a3\'b0\'e5\'c5\'e4\'d2\'ba\'a1\'a2\'ce\'c4\'cf\'d7\'cc\'e1\'c8\'a1\'a1\'a2\'b3\'a1\'be\'b0\'cf\'f2\'b5\'bc\'a1\'a2\'b9\'fd\'b3\'cc\'bc\'e0\'bf\'d8\'d3\'eb\'bd\'e1\'b9\'fb\'c6\'c0\'b9\'c0\'a3\'a9\'a1\'a3
\f0 ")\
\
def calculate_osm_and_price(base_type, volume_l, minus_list, glucose_mm, hepes_mm, extra_additives):\
    base_osm = 290 if "
\f1 \'c5\'e0\'d1\'f8\'bb\'f9
\f0 " in base_type else 285\
    base_price_per_l = 320 if "
\f1 \'c5\'e0\'d1\'f8\'bb\'f9
\f0 " in base_type else 150\
    \
    if "
\f1 \'c5\'e0\'d1\'f8\'bb\'f9
\f0 " in base_type:\
        osm = base_osm + (glucose_mm - 25.0) * 1.0 + hepes_mm * 1.1\
    else:\
        osm = base_osm + hepes_mm * 1.1\
        \
    nacl_adjust_g = 0.0\
    if osm < 280:\
        diff = 295 - osm\
        nacl_adjust_g = round((diff / 34.2) * volume_l, 2)\
        osm = 295.0\
        \
    unit_price = base_price_per_l + len(minus_list) * 20 + len(extra_additives) * 45\
    if "0.1\uc0\u956 m 
\f1 \'b3\'fd\'bf\'c5\'c1\'a3\'b3\'ac\'c2\'cb
\f0 (NTA
\f1 \'d7\'a8\'d3\'c3
\f0 )" in minus_list:\
        unit_price += 40\
    if volume_l < 5:\
        unit_price += 120\
    elif volume_l >= 10:\
        unit_price *= 0.85\
        \
    total_price = round(unit_price * volume_l, 0)\
    return round(osm, 1), nacl_adjust_g, round(unit_price, 0), total_price\
\
tab1, tab2, tab3, tab4 = st.tabs([\
    "
\f2 \uc0\u55356 \u57243 \u65039 
\f0  
\f1 \'c4\'a3\'b0\'e5\'ce\'a2\'b5\'f7\'c5\'e4\'d2\'ba
\f0 ", \
    "
\f2 \uc0\u55357 \u56516 
\f0  AI
\f1 \'ce\'c4\'cf\'d7\'cc\'e1\'c8\'a1
\f0 ", \
    "
\f2 \uc0\u55357 \u56481 
\f0  AI
\f1 \'b3\'a1\'be\'b0\'cd\'c6\'bc\'f6
\f0 ", \
    "
\f2 \uc0\u55357 \u56522 
\f0  
\f1 \'b9\'fd\'b3\'cc\'bc\'e0\'bf\'d8\'d3\'eb\'bd\'e1\'b9\'fb\'c6\'c0\'b9\'c0
\f0 "\
])\
\
with tab1:\
    base_type = st.selectbox("1. 
\f1 \'d1\'a1\'d4\'f1\'bb\'f9\'b4\'a1\'b5\'d7\'d2\'ba\'cc\'e5\'cf\'b5\'a3\'a8\'d6\'a7\'b3\'d6\'c5\'e0\'d1\'f8\'bb\'f9\'d3\'eb\'bb\'ba\'b3\'e5\'d2\'ba\'a3\'a9
\f0 ", [\
        "DMEM 
\f1 \'b8\'df\'cc\'c7\'bb\'f9\'b4\'a1\'c5\'e0\'d1\'f8\'bb\'f9
\f0 ", "RPMI-1640 
\f1 \'bb\'f9\'b4\'a1\'c5\'e0\'d1\'f8\'bb\'f9
\f0 ", "HEK293 
\f1 \'ce\'de\'d1\'aa\'c7\'e5\'ce\'ac\'b3\'d6\'c5\'e0\'d1\'f8\'bb\'f9
\f0 ",\
        "PBS 
\f1 \'c1\'d7\'cb\'e1\'d1\'ce\'bb\'ba\'b3\'e5\'d2\'ba
\f0 ", "HBSS 
\f1 \'c6\'bd\'ba\'e2\'d1\'ce\'bb\'ba\'b3\'e5\'d2\'ba
\f0 ", "HEPES 
\f1 \'cf\'b8\'b0\'fb\'b7\'d6\'d1\'a1
\f0 /
\f1 \'cf\'b4\'b5\'d3\'bb\'ba\'b3\'e5\'d2\'ba
\f0 "\
    ])\
    \
    col1, col2 = st.columns(2)\
    with col1:\
        minus_options = ["
\f1 \'c8\'a5\'b7\'d3\'ba\'ec
\f0 ", "
\f1 \'ce\'de\'b8\'c6\'c3\'be\'c0\'eb\'d7\'d3
\f0 ", "0.1\uc0\u956 m 
\f1 \'b3\'fd\'bf\'c5\'c1\'a3\'b3\'ac\'c2\'cb
\f0 (NTA
\f1 \'d7\'a8\'d3\'c3
\f0 )", "
\f1 \'ce\'de
\f0 RNase/DNase", "
\f1 \'c8\'b1
\f0 L-
\f1 \'be\'ab\'b0\'b1\'cb\'e1
\f0 ", "
\f1 \'c8\'a5\'d1\'aa\'c7\'e5
\f0 "]\
        minus_list = st.multiselect("2. 
\f1 \'bc\'f5\'b7\'a8\'d1\'a1\'cf\'ee\'a3\'a8\'c8\'b1\'ca\'a1
\f0 /
\f1 \'b3\'ac\'b4\'bf\'d6\'ca\'bf\'d8\'a3\'a9
\f0 ", minus_options, default=["
\f1 \'c8\'a5\'b7\'d3\'ba\'ec
\f0 "])\
    with col2:\
        extra_options = ["Puromycin (2\uc0\u956 g/mL)", "IL-15 (20ng/mL)", "EDTA (2mM
\f1 \'b7\'c0\'bd\'e1\'cd\'c5
\f0 )", "
\f1 \'bd\'ba\'d4\'ad\'c3\'b8
\f0 IV+DNase I
\f1 \'bd\'e2\'c0\'eb\'c3\'b8\'b0\'fc
\f0 ", "BSA (1%
\f1 \'b1\'a3\'bb\'a4\'bc\'c1
\f0 )"]\
        extra_additives = st.multiselect("3. 
\f1 \'bc\'d3\'b7\'a8\'d1\'a1\'cf\'ee\'a3\'a8\'cc\'d8\'b6\'a8\'cc\'ed\'bc\'d3\'ce\'ef\'a3\'a9
\f0 ", extra_options)\
\
    glucose_mm = st.slider("
\f1 \'b5\'f7\'bd\'da\'c6\'cf\'cc\'d1\'cc\'c7\'c5\'a8\'b6\'c8
\f0  (mM) [
\f1 \'bd\'f6\'c5\'e0\'d1\'f8\'bb\'f9\'c9\'fa\'d0\'a7
\f0 ]", 0.0, 30.0, 25.0, 0.5)\
    hepes_mm = st.slider("
\f1 \'b5\'f7\'bd\'da
\f0  HEPES 
\f1 \'bb\'ba\'b3\'e5\'bc\'c1\'c5\'a8\'b6\'c8
\f0  (mM)", 0.0, 50.0, 15.0, 1.0)\
    volume_l = st.number_input("
\f1 \'b6\'a9\'b9\'ba\'d7\'dc\'cc\'e5\'bb\'fd
\f0  (L) [1L
\f1 \'c6\'f0\'b6\'a9
\f0 ]", min_value=1, max_value=100, value=5)\
\
    osm, nacl_g, unit_p, total_p = calculate_osm_and_price(\
        base_type, volume_l, minus_list, glucose_mm, hepes_mm, extra_additives\
    )\
\
    st.divider()\
    m1, m2, m3 = st.columns(3)\
    m1.metric("
\f1 \'c0\'ed\'c2\'db\'c9\'f8\'cd\'b8\'d1\'b9
\f0 ", f"\{osm\} mOsm/kg", "
\f1 \'d5\'fd\'b3\'a3\'c7\'f8\'bc\'e4
\f0  (280-320)")\
    m2.metric("
\f1 \'d4\'a4\'b9\'c0\'b5\'a5\'bc\'db
\f0 ", f"\'a5 \{unit_p\} / L")\
    m3.metric("
\f1 \'d5\'fb\'b5\'a5\'ba\'ac\'cb\'b0\'d7\'dc\'bc\'db
\f0 ", f"\'a5 \{total_p\}")\
    \
    if nacl_g > 0:\
        st.info(f"
\f2 \uc0\u55357 \u56481 
\f0  AI 
\f1 \'c0\'ed\'bb\'af\'c6\'bd\'ba\'e2\'cc\'e1\'ca\'be\'a3\'ba\'bc\'ec\'b2\'e2\'b5\'bd\'c8\'b1\'ca\'a1\'ba\'f3\'c9\'f8\'cd\'b8\'d1\'b9\'c6\'ab\'b5\'cd\'a3\'ac\'cf\'b5\'cd\'b3\'d2\'d1\'d7\'d4\'b6\'af\'b2\'b9\'bc\'d3
\f0  **\{nacl_g\} g** 
\f1 \'d2\'bd\'d2\'a9\'bc\'b6
\f0  NaCl 
\f1 \'cb\'f8\'b6\'a8\'c9\'f8\'cd\'b8\'d1\'b9\'d6\'c1
\f0  295 mOsm/kg
\f1 \'a1\'a3
\f0 ")\
\
    if st.button("
\f2 \uc0\u9989 
\f0  
\f1 \'c9\'fa\'b3\'c9\'d7\'a8\'ca\'f4\'bc\'d3\'c3\'dc\'c5\'e4\'b7\'bd\'b5\'a5\'d3\'eb\'b1\'a8\'bc\'db\'b5\'a5
\f0 ", type="primary", use_container_width=True):\
        sku = f"CUST-2026-\{volume_l\}L"\
        st.success(f"
\f1 \'d2\'d1\'c9\'fa\'b3\'c9\'bc\'d3\'c3\'dc
\f0  SKU
\f1 \'a3\'ba
\f0 `\{sku\}`
\f1 \'a3\'ac\'d4\'a4\'bc\'c6
\f0  5 
\f1 \'b8\'f6\'b9\'a4\'d7\'f7\'c8\'d5\'c4\'da\'cd\'ea\'b3\'c9\'ce\'de\'be\'fa\'b9\'e0\'d7\'b0\'d3\'eb
\f0  COA 
\f1 \'d6\'ca\'bc\'ec\'a3\'a1
\f0 ")\
        quote_text = f"# 
\f1 \'bf\'c6\'d1\'d0\'b6\'a8\'d6\'c6\'c5\'e4\'d2\'ba\'b1\'a8\'bc\'db\'b5\'a5
\f0 \\n- **
\f1 \'d7\'a8\'ca\'f4
\f0 SKU**: \{sku\}\\n- **
\f1 \'bb\'f9\'b4\'a1\'b5\'d7\'d2\'ba
\f0 **: \{base_type\}\\n- **
\f1 \'bc\'f5\'b7\'a8\'c8\'b1\'ca\'a1
\f0 **: \{', '.join(minus_list) or '
\f1 \'ce\'de
\f0 '\}\\n- **
\f1 \'bc\'d3\'b7\'a8\'cc\'ed\'bc\'d3
\f0 **: \{', '.join(extra_additives) or '
\f1 \'ce\'de
\f0 '\}\\n- **
\f1 \'c4\'bf\'b1\'ea\'c9\'f8\'cd\'b8\'d1\'b9
\f0 **: \{osm\} mOsm/kg\\n- **
\f1 \'b6\'a9\'b9\'ba\'d7\'dc\'c1\'bf
\f0 **: \{volume_l\} L\\n- **
\f1 \'ba\'ac\'cb\'b0\'d7\'dc\'bc\'db
\f0 **: \'a5 \{total_p\}\\n"\
        st.download_button("
\f2 \uc0\u55357 \u56549 
\f0  
\f1 \'cf\'c2\'d4\'d8\'d5\'fd\'ca\'bd\'b1\'a8\'bc\'db\'b5\'a5
\f0  (.md)", data=quote_text, file_name=f"\{sku\}_
\f1 \'b1\'a8\'bc\'db\'b5\'a5
\f0 .md")\
\
with tab2:\
    st.markdown("
\f1 \'c9\'cf\'b4\'ab\'b6\'a5\'bf\'af\'ce\'c4\'cf\'d7
\f0  **PDF 
\f1 \'ce\'c4\'bc\'fe
\f0 ** 
\f1 \'bb\'f2\'d6\'b1\'bd\'d3\'d5\'b3\'cc\'f9
\f0  **Methods 
\f1 \'c5\'e4\'b7\'bd\'b6\'ce\'c2\'e4
\f0 **
\f1 \'a3\'ac
\f0 AI 
\f1 \'d7\'d4\'b6\'af\'bd\'e1\'b9\'b9\'bb\'af\'cc\'e1\'c8\'a1\'a3\'ba
\f0 ")\
    uploaded_pdf = st.file_uploader("
\f1 \'c9\'cf\'b4\'ab\'d3\'a2\'ce\'c4\'ce\'c4\'cf\'d7
\f0  PDF
\f1 \'a3\'a8\'bf\'c9\'d1\'a1\'a3\'a9
\f0 ", type=["pdf"])\
    sample_text = "Cells were maintained in phenol red-free DMEM supplemented with 1.0 mM low glucose, 2 mM L-glutamine, 15 mM HEPES, 20 ng/mL recombinant human IL-15, and 2 \uc0\u956 g/mL puromycin at pH 7.3."\
    \
    if uploaded_pdf is not None:\
        reader = PdfReader(uploaded_pdf)\
        extracted = "\\n".join([page.extract_text() or "" for page in reader.pages[:3]])\
        lit_text = st.text_area("
\f1 \'d2\'d1\'cc\'e1\'c8\'a1
\f0  PDF 
\f1 \'c7\'b0
\f0 3
\f1 \'d2\'b3\'ce\'c4\'b1\'be\'a3\'a8\'bf\'c9\'b2\'c3\'bc\'f4\'b1\'a3\'c1\'f4\'c5\'e4\'b7\'bd\'b6\'ce\'c2\'e4\'a3\'a9
\f0 ", value=extracted[:1500], height=150)\
    else:\
        lit_text = st.text_area("
\f1 \'ce\'c4\'cf\'d7\'c5\'e4\'b7\'bd\'ce\'c4\'b1\'be\'ca\'e4\'c8\'eb
\f0 ", value=sample_text, height=120)\
    \
    if st.button("
\f2 \uc0\u55357 \u56960 
\f0  AI 
\f1 \'d2\'bb\'bc\'fc\'bd\'e2\'ce\'f6\'ce\'c4\'cf\'d7\'c5\'e4\'b7\'bd
\f0 ", use_container_width=True):\
        if not api_key:\
            st.info("
\f1 \'b5\'b1\'c7\'b0\'b4\'a6\'d3\'da\'a1\'be\'c3\'e2
\f0  API Key 
\f1 \'d1\'dd\'ca\'be\'c4\'a3\'ca\'bd\'a1\'bf\'a3\'ac\'d2\'d1\'ce\'aa\'c4\'fa\'c4\'a3\'c4\'e2\'b8\'df\'be\'ab\'b6\'c8\'bd\'e2\'ce\'f6\'bd\'e1\'b9\'fb\'a3\'ba
\f0 ")\
            demo_items = [\
                \{"
\f1 \'d7\'e9\'b7\'d6\'c3\'fb\'b3\'c6
\f0 ": "Phenol Red-Free DMEM Base", "
\f1 \'c5\'a8\'b6\'c8
\f0 ": 1.0, "
\f1 \'b5\'a5\'ce\'bb
\f0 ": "\'d7", "
\f1 \'c0\'e0\'b1\'f0
\f0 ": "
\f1 \'ce\'de\'b7\'d3\'ba\'ec\'bb\'f9\'b4\'a1\'d2\'ba
\f0 "\},\
                \{"
\f1 \'d7\'e9\'b7\'d6\'c3\'fb\'b3\'c6
\f0 ": "D-Glucose (
\f1 \'b5\'cd\'cc\'c7\'b6\'a8\'d6\'c6
\f0 )", "
\f1 \'c5\'a8\'b6\'c8
\f0 ": 1.0, "
\f1 \'b5\'a5\'ce\'bb
\f0 ": "mM", "
\f1 \'c0\'e0\'b1\'f0
\f0 ": "
\f1 \'cc\'bc\'d4\'b4
\f0 /
\f1 \'c4\'dc\'c1\'bf\'b5\'d7\'ce\'ef
\f0 "\},\
                \{"
\f1 \'d7\'e9\'b7\'d6\'c3\'fb\'b3\'c6
\f0 ": "L-Glutamine", "
\f1 \'c5\'a8\'b6\'c8
\f0 ": 2.0, "
\f1 \'b5\'a5\'ce\'bb
\f0 ": "mM", "
\f1 \'c0\'e0\'b1\'f0
\f0 ": "
\f1 \'b0\'b1\'bb\'f9\'cb\'e1
\f0 "\},\
                \{"
\f1 \'d7\'e9\'b7\'d6\'c3\'fb\'b3\'c6
\f0 ": "HEPES Buffer", "
\f1 \'c5\'a8\'b6\'c8
\f0 ": 15.0, "
\f1 \'b5\'a5\'ce\'bb
\f0 ": "mM", "
\f1 \'c0\'e0\'b1\'f0
\f0 ": "pH
\f1 \'bb\'ba\'b3\'e5\'bc\'c1
\f0 "\},\
                \{"
\f1 \'d7\'e9\'b7\'d6\'c3\'fb\'b3\'c6
\f0 ": "Recombinant Human IL-15", "
\f1 \'c5\'a8\'b6\'c8
\f0 ": 20.0, "
\f1 \'b5\'a5\'ce\'bb
\f0 ": "ng/mL", "
\f1 \'c0\'e0\'b1\'f0
\f0 ": "
\f1 \'ba\'da\'ba\'d0\'c5\'a8\'cb\'f5\'d2\'f2\'d7\'d3\'b0\'fc
\f0 "\},\
                \{"
\f1 \'d7\'e9\'b7\'d6\'c3\'fb\'b3\'c6
\f0 ": "Puromycin", "
\f1 \'c5\'a8\'b6\'c8
\f0 ": 2.0, "
\f1 \'b5\'a5\'ce\'bb
\f0 ": "\uc0\u956 g/mL", "
\f1 \'c0\'e0\'b1\'f0
\f0 ": "
\f1 \'c9\'b8\'d1\'a1\'bf\'b9\'c9\'fa\'cb\'d8
\f0 "\}\
            ]\
            st.data_editor(pd.DataFrame(demo_items), num_rows="dynamic", use_container_width=True)\
            st.success("
\f2 \uc0\u9989 
\f0  
\f1 \'bd\'e2\'ce\'f6\'cd\'ea\'b3\'c9\'a3\'a1\'d6\'a7\'b3\'d6\'d6\'b1\'bd\'d3\'d4\'da\'c9\'cf\'b7\'bd\'b1\'ed\'b8\'f1\'cb\'ab\'bb\'f7\'d0\'de\'b8\'c4\'ca\'fd\'d6\'b5\'a3\'ac\'c8\'b7\'c8\'cf\'ba\'f3\'bc\'b4\'bf\'c9\'cc\'e1\'bd\'bb\'c9\'fa\'b2\'fa\'a1\'a3
\f0 ")\
        else:\
            with st.spinner("
\f1 \'d5\'fd\'d4\'da\'b5\'f7\'d3\'c3\'b4\'f3\'c4\'a3\'d0\'cd\'bd\'e2\'ce\'f6\'ce\'c4\'cf\'d7\'c5\'e4\'b7\'bd
\f0 ..."):\
                try:\
                    client = OpenAI(api_key=api_key, base_url=base_url)\
                    prompt = f"
\f1 \'b4\'d3\'d2\'d4\'cf\'c2\'ce\'c4\'cf\'d7\'ce\'c4\'b1\'be\'cc\'e1\'c8\'a1\'c5\'e0\'d1\'f8\'bb\'f9\'bb\'f2\'bb\'ba\'b3\'e5\'d2\'ba\'c5\'e4\'b7\'bd\'a3\'ac\'d1\'cf\'b8\'f1\'ca\'e4\'b3\'f6
\f0 JSON
\f1 \'ca\'fd\'d7\'e9\'a3\'ac\'d7\'d6\'b6\'ce\'ce\'aa
\f0  component, concentration, unit, category
\f1 \'a3\'ba
\f0 \\n\{lit_text\}"\
                    resp = client.chat.completions.create(\
                        model=model_name,\
                        messages=[\{"role": "user", "content": prompt\}],\
                        response_format=\{"type": "json_object"\}\
                    )\
                    raw = json.loads(resp.choices[0].message.content)\
                    items = raw if isinstance(raw, list) else list(raw.values())[0]\
                    st.data_editor(pd.DataFrame(items), num_rows="dynamic", use_container_width=True)\
                except Exception as e:\
                    st.error(f"API 
\f1 \'b5\'f7\'d3\'c3\'ca\'a7\'b0\'dc\'a3\'ba
\f0 \{e\}")\
\
with tab3:\
    domain = st.radio("
\f1 \'d1\'a1\'d4\'f1\'c4\'fa\'b5\'c4\'d1\'d0\'be\'bf\'b7\'bd\'cf\'f2\'a3\'ba
\f0 ", [\
        "
\f1 \'cd\'e2\'c3\'da\'cc\'e5\'d3\'eb\'b9\'a4\'b3\'cc\'bb\'af\'c4\'d2\'c5\'dd
\f0  (EVs)",\
        "
\f1 \'d6\'d7\'c1\'f6\'c3\'e2\'d2\'df\'d3\'eb\'cf\'b8\'b0\'fb\'d6\'ce\'c1\'c6
\f0  (CAR-T / NK / TIL)",\
        "
\f1 \'b6\'e0\'c9\'ab\'c1\'f7\'ca\'bd\'d3\'eb\'bb\'ee\'cf\'b8\'b0\'fb\'b7\'d6\'d1\'a1
\f0  (FACS)"\
    ])\
    \
    if domain == "
\f1 \'cd\'e2\'c3\'da\'cc\'e5\'d3\'eb\'b9\'a4\'b3\'cc\'bb\'af\'c4\'d2\'c5\'dd
\f0  (EVs)":\
        st.info("
\f2 \uc0\u55356 \u57263 
\f0  **
\f1 \'cd\'c6\'bc\'f6\'bb\'c6\'bd\'f0\'cc\'d7\'d7\'b0\'a3\'ba\'ce\'de\'cd\'e2\'c3\'da\'cc\'e5\'b5\'cd\'b5\'f2\'cd\'f6\'ca\'d5\'bb\'f1\'b7\'bd\'b0\'b8
\f0 **")\
        st.markdown("""\
        * **
\f1 \'b6\'a8\'d6\'c6\'c5\'e0\'d1\'f8\'bb\'f9
\f0 **
\f1 \'a3\'ba
\f0 `CS-01 
\f1 \'ce\'de\'cd\'e2\'c3\'da\'cc\'e5\'b3\'ac\'b5\'cd\'c4\'da\'b6\'be\'cb\'d8\'ce\'ac\'b3\'d6\'c5\'e0\'d1\'f8\'bb\'f9
\f0 `
\f1 \'a3\'a8\'cc\'ed\'bc\'d3\'d6\'d8\'d7\'e9\'d2\'c8\'b5\'ba\'cb\'d8
\f0 +
\f1 \'bf\'b9\'d1\'f5\'bb\'af\'bc\'c1\'a3\'ac
\f0 48h
\f1 \'bc\'a2\'b6\'f6\'bb\'ee\'c2\'ca
\f0  >92%
\f1 \'a3\'ac\'c1\'e3\'c5\'a3\'d4\'b4\'cd\'e2\'c3\'da\'cc\'e5\'ce\'db\'c8\'be\'a3\'a9
\f0 \
        * **
\f1 \'c5\'e4\'cc\'d7\'bb\'ba\'b3\'e5\'d2\'ba
\f0 **
\f1 \'a3\'ba
\f0 `CS-03 NTA/TFF 
\f1 \'d7\'a8\'d3\'c3
\f0  0.1\uc0\u956 m 
\f1 \'b3\'fd\'bf\'c5\'c1\'a3\'b3\'ac\'c2\'cb
\f0  PBS`
\f1 \'a3\'a8\'cf\'fb\'b3\'fd\'c4\'c9\'c3\'d7\'c1\'a3\'b6\'c8\'d2\'c7\'b1\'b3\'be\'b0\'ce\'a2\'c1\'a3\'b8\'c9\'c8\'c5\'a3\'a9
\f0 \
        * **
\f1 \'cc\'d7\'d7\'b0\'cc\'e5\'d1\'e9\'bc\'db
\f0 **
\f1 \'a3\'ba
\f0 **\'a5 380 / 
\f1 \'cc\'d7
\f0 **
\f1 \'a3\'a8\'ba\'ac
\f0  500mL 
\f1 \'c5\'e0\'d1\'f8\'bb\'f9
\f0  + 1000mL 
\f1 \'ce\'de\'bf\'c5\'c1\'a3\'bb\'ba\'b3\'e5\'d2\'ba\'a3\'ac\'c1\'a2\'ca\'a1
\f0  \'a550
\f1 \'a3\'a9
\f0 \
        """)\
    elif domain == "
\f1 \'d6\'d7\'c1\'f6\'c3\'e2\'d2\'df\'d3\'eb\'cf\'b8\'b0\'fb\'d6\'ce\'c1\'c6
\f0  (CAR-T / NK / TIL)":\
        st.info("
\f2 \uc0\u55356 \u57263 
\f0  **
\f1 \'cd\'c6\'bc\'f6\'bb\'c6\'bd\'f0\'cc\'d7\'d7\'b0\'a3\'ba\'bf\'b9\'ba\'c4\'bd\'df\'bc\'c7\'d2\'e4\'b1\'ed\'d0\'cd\'c0\'a9\'d4\'f6\'b7\'bd\'b0\'b8
\f0 **")\
        st.markdown("""\
        * **
\f1 \'b6\'a8\'d6\'c6\'c5\'e0\'d1\'f8\'bb\'f9
\f0 **
\f1 \'a3\'ba
\f0 `CS-02 
\f1 \'b5\'cd\'cc\'c7
\f0 /
\f1 \'b0\'eb\'c8\'e9\'cc\'c7\'b4\'fa\'d0\'bb\'d6\'d8\'b1\'e0\'b3\'cc\'ce\'de\'d1\'aa\'c7\'e5\'c5\'e0\'d1\'f8\'bb\'f9
\f0 ` + `100\'d7 IL-7/IL-15/IL-21 
\f1 \'c5\'a8\'cb\'f5\'cc\'ed\'bc\'d3\'b0\'fc
\f0 `
\f1 \'a3\'a8\'d2\'d6\'d6\'c6
\f0  PD-1 
\f1 \'d6\'d5\'c4\'a9\'ba\'c4\'bd\'df\'a3\'ac\'b8\'bb\'bc\'af
\f0  Tscm 
\f1 \'bc\'c7\'d2\'e4\'cf\'b8\'b0\'fb\'a3\'a9
\f0 \
        * **
\f1 \'c5\'e4\'cc\'d7\'bb\'ba\'b3\'e5\'d2\'ba
\f0 **
\f1 \'a3\'ba
\f0 `CS-05 
\f1 \'ce\'de\'c4\'da\'b6\'be\'cb\'d8\'b5\'cd\'b5\'e7\'b5\'bc\'c2\'ca\'c3\'e2\'d2\'df\'cf\'b8\'b0\'fb\'b5\'e7\'d7\'aa\'d2\'ba
\f0 `\
        * **
\f1 \'cc\'d7\'d7\'b0\'cc\'e5\'d1\'e9\'bc\'db
\f0 **
\f1 \'a3\'ba
\f0 **\'a5 680 / 
\f1 \'cc\'d7
\f0 **\
        """)\
    else:\
        st.info("
\f2 \uc0\u55356 \u57263 
\f0  **
\f1 \'cd\'c6\'bc\'f6\'bb\'c6\'bd\'f0\'cc\'d7\'d7\'b0\'a3\'ba\'ca\'b5\'cc\'e5\'c1\'f6\'b8\'df\'bb\'ee\'c2\'ca\'b5\'a5\'cf\'b8\'b0\'fb\'bd\'e2\'c0\'eb\'d3\'eb\'c1\'f7\'ca\'bd\'b7\'d6\'d1\'a1\'b7\'bd\'b0\'b8
\f0 **")\
        st.markdown("""\
        * **
\f1 \'c5\'e4\'cc\'d7\'bb\'ba\'b3\'e5\'d2\'ba
\f0  1**
\f1 \'a3\'ba
\f0 `CS-04 
\f1 \'bc\'b4\'d3\'c3\'d0\'cd\'d0\'a1\'ca\'f3\'ca\'b5\'cc\'e5\'c1\'f6\'bd\'e2\'c0\'eb\'cf\'fb\'bb\'af\'d2\'ba
\f0 `
\f1 \'a3\'a8\'d3\'c5\'bb\'af\'b1\'c8\'c0\'fd\'bd\'ba\'d4\'ad\'c3\'b8
\f0 IV+DNase I
\f1 \'a3\'ac\'b1\'a3\'bb\'a4
\f0  CD4/CD8/CD11c 
\f1 \'bf\'b9\'d4\'ad\'b2\'bb\'b1\'bb\'c3\'b8\'c7\'d0\'a3\'a9
\f0 \
        * **
\f1 \'c5\'e4\'cc\'d7\'bb\'ba\'b3\'e5\'d2\'ba
\f0  2**
\f1 \'a3\'ba
\f0 `
\f1 \'ce\'de\'b5\'fe\'b5\'aa\'bb\'af\'c4\'c6\'ba\'ac
\f0  EDTA/HEPES 
\f1 \'bb\'ee\'cf\'b8\'b0\'fb\'b7\'d6\'d1\'a1\'bb\'ba\'b3\'e5\'d2\'ba
\f0 `
\f1 \'a3\'a8\'b7\'c0\'d6\'b9\'d5\'b3\'c1\'ac\'b6\'c2\'c5\'e7\'d7\'ec\'a3\'a9
\f0 \
        * **
\f1 \'cc\'d7\'d7\'b0\'cc\'e5\'d1\'e9\'bc\'db
\f0 **
\f1 \'a3\'ba
\f0 **\'a5 490 / 
\f1 \'cc\'d7
\f0 **\
        """)\
\
with tab4:\
    st.subheader("
\f2 \uc0\u55357 \u56520 
\f0  1. 
\f1 \'c5\'e0\'d1\'f8\'b9\'fd\'b3\'cc\'ca\'fd\'d7\'d6\'c2\'cf\'c9\'fa\'d3\'eb\'b6\'af\'cc\'ac\'c1\'f7\'bc\'d3\'bc\'e0\'bf\'d8
\f0 ")\
    \
    c1, c2, c3 = st.columns(3)\
    with c1:\
        exp_sku = st.text_input("
\f1 \'b9\'d8\'c1\'aa\'c5\'e4\'b7\'bd
\f0  SKU", value="CUST-2026-5L")\
    with c2:\
        culture_vol_ml = st.number_input("
\f1 \'b5\'b1\'c7\'b0\'c5\'e0\'d1\'f8\'d7\'dc\'cc\'e5\'bb\'fd
\f0  (mL)", min_value=10, max_value=10000, value=200)\
    with c3:\
        current_day = st.selectbox("
\f1 \'b5\'b1\'c7\'b0\'c5\'e0\'d1\'f8\'cc\'ec\'ca\'fd
\f0 ", ["Day 1", "Day 2", "Day 3", "Day 4", "Day 5", "Day 6"], index=2)\
\
    st.markdown("**
\f1 \'c2\'bc\'c8\'eb\'bd\'f1\'c8\'d5\'ca\'b5\'ca\'b1\'bc\'e0\'b2\'e2\'ca\'fd\'be\'dd\'a3\'a8\'d6\'a7\'b3\'d6\'d6\'b1\'bd\'d3\'d0\'de\'b8\'c4\'c0\'fa\'ca\'b7\'bc\'c7\'c2\'bc\'b9\'db\'b2\'ec\'c7\'fa\'cf\'df\'b1\'e4\'bb\'af\'a3\'a9\'a3\'ba
\f0 **")\
    default_log = pd.DataFrame(\{\
        "
\f1 \'c5\'e0\'d1\'f8\'cc\'ec\'ca\'fd
\f0 ": ["Day 0", "Day 1", "Day 2", "Day 3"],\
        "
\f1 \'bb\'ee\'cf\'b8\'b0\'fb\'c3\'dc\'b6\'c8
\f0  (\'d710^6/mL)": [0.5, 1.1, 2.4, 4.2],\
        "
\f1 \'cf\'b8\'b0\'fb\'bb\'ee\'c2\'ca
\f0  (%)": [98.5, 97.8, 96.2, 94.5],\
        "
\f1 \'c5\'e0\'d1\'f8\'bb\'f9
\f0 pH
\f1 \'b9\'c0\'cb\'e3
\f0 ": [7.35, 7.28, 7.18, 7.05]\
    \})\
    log_df = st.data_editor(default_log, num_rows="dynamic", use_container_width=True)\
\
    chart_data = log_df.set_index("
\f1 \'c5\'e0\'d1\'f8\'cc\'ec\'ca\'fd
\f0 ")[["
\f1 \'bb\'ee\'cf\'b8\'b0\'fb\'c3\'dc\'b6\'c8
\f0  (\'d710^6/mL)", "
\f1 \'cf\'b8\'b0\'fb\'bb\'ee\'c2\'ca
\f0  (%)"]]\
    st.line_chart(chart_data)\
\
    latest_vcd = float(log_df["
\f1 \'bb\'ee\'cf\'b8\'b0\'fb\'c3\'dc\'b6\'c8
\f0  (\'d710^6/mL)"].iloc[-1])\
    latest_via = float(log_df["
\f1 \'cf\'b8\'b0\'fb\'bb\'ee\'c2\'ca
\f0  (%)"].iloc[-1])\
    \
    if latest_via < 85.0:\
        st.error(f"
\f2 \uc0\u9888 \u65039 
\f0  **AI 
\f1 \'d2\'ec\'b3\'a3\'d4\'a4\'be\'af
\f0 **
\f1 \'a3\'ba\'b5\'b1\'c7\'b0\'bb\'ee\'c2\'ca\'d2\'d1\'bd\'b5\'d6\'c1
\f0  **\{latest_via\}%**
\f1 \'a3\'a8\'b5\'cd\'d3\'da
\f0  85% 
\f1 \'be\'af\'bd\'e4\'cf\'df\'a3\'a9\'a3\'ac\'b2\'bb\'bd\'a8\'d2\'e9\'bc\'cc\'d0\'f8\'b8\'df\'c5\'a8\'b6\'c8\'b2\'b9\'c1\'cf\'a3\'ac\'bd\'a8\'d2\'e9\'c1\'a2\'bc\'b4\'c0\'eb\'d0\'c4\'bb\'bb\'d2\'ba\'b2\'a2\'bc\'ec\'b2\'e9\'ca\'c7\'b7\'f1\'b4\'e6\'d4\'da\'d6\'a7\'d4\'ad\'cc\'e5\'bb\'f2\'bc\'f4\'c7\'d0\'c1\'a6\'b9\'fd\'b8\'df\'ce\'ca\'cc\'e2\'a3\'a1
\f0 ")\
    elif latest_vcd >= 3.0:\
        feed_vol = round(culture_vol_ml * 0.04, 1)\
        st.info(f"
\f2 \uc0\u55357 \u56457 
\f0  **AI 
\f1 \'c1\'f7\'bc\'d3\'b2\'b9\'c1\'cf\'d6\'b8\'c1\'ee
\f0 **
\f1 \'a3\'ba\'bc\'ec\'b2\'e2\'b5\'bd\'cf\'b8\'b0\'fb\'d2\'d1\'bd\'f8\'c8\'eb\'b8\'df\'c3\'dc\'b6\'c8\'b6\'d4\'ca\'fd\'c9\'fa\'b3\'a4\'c6\'da\'a3\'a8\'c3\'dc\'b6\'c8
\f0  **\{latest_vcd\}\'d710\uc0\u8310 /mL**
\f1 \'a3\'ac\'bb\'ee\'c2\'ca
\f0  **\{latest_via\}%**
\f1 \'a3\'a9\'a3\'ac\'bb\'f9\'b4\'a1\'d3\'aa\'d1\'f8\'bc\'b4\'bd\'ab\'ba\'c4\'be\'a1\'a1\'a3\'bd\'a8\'d2\'e9\'c1\'a2\'bc\'b4\'c1\'f7\'bc\'d3
\f0  **\{feed_vol\} mL
\f1 \'a3\'a8
\f0 4% 
\f1 \'cc\'e5\'bb\'fd\'a3\'a9
\f0 ** `AS-18 
\f1 \'b8\'df\'c5\'a8\'cb\'f5\'b2\'b9\'c1\'cf\'c5\'e0\'d1\'f8\'bb\'f9
\f0 `
\f1 \'a3\'ac\'d4\'a4\'bc\'c6\'bf\'c9\'bd\'ab\'d7\'ee\'d6\'d5\'b2\'fa\'ce\'ef\'b2\'fa\'c1\'bf\'cc\'e1\'c9\'fd
\f0  **45%~60%**
\f1 \'a1\'a3
\f0 ")\
    else:\
        st.success(f"
\f2 \uc0\u9989 
\f0  **AI 
\f1 \'d7\'b4\'cc\'ac\'c6\'c0\'b9\'c0
\f0 **
\f1 \'a3\'ba\'b5\'b1\'c7\'b0\'cf\'b8\'b0\'fb\'b4\'a6\'d3\'da\'d4\'e7\'c6\'da\'ce\'c8\'b2\'bd\'d4\'f6\'d6\'b3\'bd\'d7\'b6\'ce\'a3\'a8\'c3\'dc\'b6\'c8
\f0  **\{latest_vcd\}\'d710\uc0\u8310 /mL**
\f1 \'a3\'ac\'bb\'ee\'c2\'ca
\f0  **\{latest_via\}%**
\f1 \'a3\'a9\'a3\'ac\'d3\'aa\'d1\'f8\'b3\'e4\'d7\'e3\'a3\'ac\'d4\'dd\'ce\'de\'d0\'e8\'b2\'b9\'c1\'cf\'a3\'ac\'bd\'a8\'d2\'e9
\f0  24 
\f1 \'d0\'a1\'ca\'b1\'ba\'f3\'b8\'b4\'b2\'e2\'a1\'a3
\f0 ")\
\
    st.divider()\
    st.subheader("
\f2 \uc0\u55356 \u57263 
\f0  2. 
\f1 \'d6\'d5\'b5\'e3\'b1\'ed\'d0\'cd\'bd\'e1\'b9\'fb\'c6\'c0\'b9\'c0\'d3\'eb
\f0  AI 2.0 
\f1 \'c5\'e4\'b7\'bd\'b5\'fc\'b4\'fa
\f0 ")\
    \
    eval_type = st.selectbox("
\f1 \'d1\'a1\'d4\'f1\'d6\'d5\'b5\'e3\'bc\'ec\'b2\'e2\'c6\'c0\'b9\'c0\'c0\'e0\'d0\'cd\'a3\'ba
\f0 ", [\
        "
\f1 \'cd\'e2\'c3\'da\'cc\'e5
\f0  / 
\f1 \'b9\'a4\'b3\'cc\'bb\'af\'c4\'d2\'c5\'dd
\f0  (NTA 
\f1 \'c1\'a3\'be\'b6\'c5\'a8\'b6\'c8
\f0  + BCA 
\f1 \'b4\'bf\'b6\'c8\'c6\'c0\'b9\'c0
\f0 )",\
        "
\f1 \'d6\'d7\'c1\'f6\'c3\'e2\'d2\'df
\f0  / CAR-T 
\f1 \'cf\'b8\'b0\'fb
\f0  (
\f1 \'c1\'f7\'ca\'bd\'b1\'ed\'d0\'cd
\f0  + 
\f1 \'ba\'c4\'bd\'df\'c2\'ca\'c6\'c0\'b9\'c0
\f0 )"\
    ])\
\
    uploaded_img = st.file_uploader("
\f1 \'c9\'cf\'b4\'ab\'cf\'d4\'ce\'a2\'be\'b5\'cf\'b8\'b0\'fb\'d7\'b4\'cc\'ac\'cd\'bc\'bb\'f2\'c1\'f7\'ca\'bd
\f0 /NTA
\f1 \'d4\'ad\'ca\'bc\'bd\'d8\'cd\'bc\'a3\'a8\'bf\'c9\'d1\'a1\'a3\'a9
\f0 ", type=["png", "jpg", "jpeg"])\
    if uploaded_img is not None:\
        st.image(uploaded_img, caption="
\f1 \'d2\'d1\'c9\'cf\'b4\'ab\'ca\'b5\'d1\'e9\'bc\'e0\'b2\'e2\'cd\'bc\'cf\'f1\'a3\'a8
\f0 AI 
\f1 \'ca\'d3\'be\'f5\'d6\'ca\'bf\'d8\'c1\'f4\'b5\'b5\'a3\'a9
\f0 ", width=300)\
\
    if "
\f1 \'cd\'e2\'c3\'da\'cc\'e5
\f0 " in eval_type:\
        e1, e2 = st.columns(2)\
        with e1:\
            nta_conc = st.number_input("NTA 
\f1 \'ca\'b5\'b2\'e2\'bf\'c5\'c1\'a3\'c5\'a8\'b6\'c8
\f0  (\'d710^10 particles/mL)", value=4.8, step=0.1)\
        with e2:\
            bca_prot = st.number_input("BCA 
\f1 \'ca\'b5\'b2\'e2\'d7\'dc\'b5\'b0\'b0\'d7\'c5\'a8\'b6\'c8
\f0  (\uc0\u956 g/mL)", value=120.0, step=5.0)\
        \
        purity_ratio = round((nta_conc * 1e10) / (bca_prot + 1e-5) / 1e8, 2)\
        score = min(98, int(70 + purity_ratio * 5))\
        \
        m_a, m_b = st.columns(2)\
        m_a.metric("
\f1 \'cd\'e2\'c3\'da\'cc\'e5\'b4\'bf\'b6\'c8\'b1\'c8
\f0  (\'d710^8 
\f1 \'bf\'c5\'c1\'a3
\f0 /\uc0\u956 g
\f1 \'b5\'b0\'b0\'d7
\f0 )", f"\{purity_ratio\}", "
\f1 \'b8\'df\'d3\'da\'d0\'d0\'d2\'b5\'bb\'f9\'d7\'bc
\f0  (2.5)")\
        m_b.metric("AI 
\f1 \'c5\'e4\'b7\'bd\'d7\'db\'ba\'cf\'d0\'a7\'c4\'dc\'c6\'c0\'b7\'d6
\f0 ", f"\{score\} / 100 
\f1 \'b7\'d6
\f0 ", "
\f1 \'d3\'c5\'d0\'e3
\f0  (A
\f1 \'bc\'b6
\f0 )")\
        st.warning("
\f2 \uc0\u55357 \u56580 
\f0  **AI 2.0 
\f1 \'b5\'fc\'b4\'fa\'d3\'c5\'bb\'af\'bd\'a8\'d2\'e9
\f0 **
\f1 \'a3\'ba\'b5\'b1\'c7\'b0\'ce\'de\'cd\'e2\'c3\'da\'cc\'e5\'c5\'e4\'b7\'bd\'b4\'bf\'b6\'c8\'b1\'ed\'cf\'d6\'d3\'c5\'d2\'ec\'a3\'a1\'c8\'f4\'cf\'a3\'cd\'fb\'bd\'f8\'d2\'bb\'b2\'bd\'bd\'ab\'bf\'c5\'c1\'a3\'b2\'fa\'c1\'bf\'cc\'e1\'c9\'fd
\f0  30%
\f1 \'a3\'ac
\f0 AI 
\f1 \'bd\'a8\'d2\'e9\'d4\'da
\f0  **2.0 
\f1 \'b5\'fc\'b4\'fa\'b0\'e6
\f0 ** 
\f1 \'d6\'d0\'bd\'ab\'d6\'d8\'d7\'e9\'d2\'c8\'b5\'ba\'cb\'d8\'c5\'a8\'b6\'c8\'b4\'d3
\f0  5 mg/L 
\f1 \'ce\'a2\'b5\'f7\'d6\'c1
\f0  **8 mg/L**
\f1 \'a3\'ac\'b2\'a2\'d4\'f6\'bc\'d3
\f0  **0.5 mM 
\f1 \'b1\'fb\'cd\'aa\'cb\'e1\'c4\'c6
\f0 ** 
\f1 \'d1\'d3\'bb\'ba\'ce\'de\'d1\'aa\'c7\'e5\'bc\'a2\'b6\'f6\'c6\'da\'b5\'f2\'cd\'f6\'a1\'a3
\f0 ")\
    else:\
        f1, f2 = st.columns(2)\
        with f1:\
            tcm_pct = st.slider("
\f1 \'c1\'f7\'ca\'bd\'bc\'ec\'b2\'e2\'a3\'ba
\f0 CD62L+ 
\f1 \'bc\'c7\'d2\'e4\'d0\'cd
\f0  T 
\f1 \'cf\'b8\'b0\'fb\'d5\'bc\'b1\'c8
\f0  (%)", 0, 100, 62)\
        with f2:\
            pd1_pct = st.slider("
\f1 \'c1\'f7\'ca\'bd\'bc\'ec\'b2\'e2\'a3\'ba
\f0 PD-1+ 
\f1 \'ba\'c4\'bd\'df\'b1\'ea\'d6\'be\'ce\'ef\'d5\'bc\'b1\'c8
\f0  (%)", 0, 100, 14)\
\
}
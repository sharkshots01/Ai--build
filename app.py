import io
import json
import numpy as np
from openai import OpenAI
import pandas as pd
from pypdf import PdfReader
import streamlit as st

st.set_page_config(
    page_title="AI 智配液 · 实验室数据与工艺工作台",
    page_icon="🧪",
    layout="wide",
)

st.title("🧪 AI 智配液 · 实验室数据模式与全生命周期工作台")
st.caption(
    "实验室结构化数据沉淀 (ELN) · 动力学自动计算 · AI 配方设计 · 过程监控评估闭环"
)

# 初始化内存多批次数据库（预置2组典型示范批次，方便直接查看对比效果）
if "db_meta" not in st.session_state:
  st.session_state.db_meta = pd.DataFrame([
      {
          "Batch_ID": "20261210-HEK-01",
          "Cell_Line": "HEK293F-EVs",
          "Passage_Number": 12,
          "Process_Mode": "Batch (批次培养)",
          "Basal_Medium_SKU": "DMEM-HG (高糖基础液)",
          "Vessel_Type": "125mL 摇瓶",
          "Initial_Volume_mL": 30.0,
          "Seeding_Density": 0.50,
          "Temp_C": 37.0,
      },
      {
          "Batch_ID": "20261212-HEK-02",
          "Cell_Line": "HEK293F-EVs",
          "Passage_Number": 12,
          "Process_Mode": "Fed-batch (流加培养)",
          "Basal_Medium_SKU": "CS-01 (无外泌体维持液)",
          "Vessel_Type": "125mL 摇瓶",
          "Initial_Volume_mL": 30.0,
          "Seeding_Density": 0.50,
          "Temp_C": 37.0,
      },
  ])

if "db_ts" not in st.session_state:
  st.session_state.db_ts = pd.DataFrame([
      {
          "Batch_ID": "20261210-HEK-01",
          "Culture_Day": 0,
          "Elapsed_Hours": 0,
          "VCD": 0.50,
          "Viability_Pct": 98.5,
          "pH": 7.35,
          "Glucose_mM": 25.0,
          "Lactate_mM": 1.2,
          "Feed_Volume_mL": 0.0,
      },
      {
          "Batch_ID": "20261210-HEK-01",
          "Culture_Day": 1,
          "Elapsed_Hours": 24,
          "VCD": 1.15,
          "Viability_Pct": 97.8,
          "pH": 7.25,
          "Glucose_mM": 19.5,
          "Lactate_mM": 4.5,
          "Feed_Volume_mL": 0.0,
      },
      {
          "Batch_ID": "20261210-HEK-01",
          "Culture_Day": 2,
          "Elapsed_Hours": 48,
          "VCD": 2.30,
          "Viability_Pct": 94.0,
          "pH": 7.08,
          "Glucose_mM": 11.0,
          "Lactate_mM": 11.2,
          "Feed_Volume_mL": 0.0,
      },
      {
          "Batch_ID": "20261210-HEK-01",
          "Culture_Day": 3,
          "Elapsed_Hours": 72,
          "VCD": 2.85,
          "Viability_Pct": 84.5,
          "pH": 6.88,
          "Glucose_mM": 3.2,
          "Lactate_mM": 18.5,
          "Feed_Volume_mL": 0.0,
      },
      {
          "Batch_ID": "20261212-HEK-02",
          "Culture_Day": 0,
          "Elapsed_Hours": 0,
          "VCD": 0.50,
          "Viability_Pct": 98.8,
          "pH": 7.36,
          "Glucose_mM": 25.0,
          "Lactate_mM": 1.1,
          "Feed_Volume_mL": 0.0,
      },
      {
          "Batch_ID": "20261212-HEK-02",
          "Culture_Day": 1,
          "Elapsed_Hours": 24,
          "VCD": 1.25,
          "Viability_Pct": 98.2,
          "pH": 7.28,
          "Glucose_mM": 20.2,
          "Lactate_mM": 3.8,
          "Feed_Volume_mL": 0.0,
      },
      {
          "Batch_ID": "20261212-HEK-02",
          "Culture_Day": 2,
          "Elapsed_Hours": 48,
          "VCD": 2.95,
          "Viability_Pct": 97.1,
          "pH": 7.20,
          "Glucose_mM": 14.5,
          "Lactate_mM": 7.4,
          "Feed_Volume_mL": 1.2,
      },
      {
          "Batch_ID": "20261212-HEK-02",
          "Culture_Day": 3,
          "Elapsed_Hours": 72,
          "VCD": 5.40,
          "Viability_Pct": 95.6,
          "pH": 7.15,
          "Glucose_mM": 12.0,
          "Lactate_mM": 9.8,
          "Feed_Volume_mL": 1.2,
      },
  ])

if "db_end" not in st.session_state:
  st.session_state.db_end = pd.DataFrame([
      {
          "Batch_ID": "20261210-HEK-01",
          "Harvest_Day": 3,
          "Final_Volume_mL": 28.0,
          "Harvest_Viability_Pct": 84.5,
          "Product_Titer": 2.1,
          "Unit": "×10^10 particles/mL",
          "Purity_Metric": 1.85,
          "Status": "Success",
      },
      {
          "Batch_ID": "20261212-HEK-02",
          "Harvest_Day": 3,
          "Final_Volume_mL": 30.5,
          "Harvest_Viability_Pct": 95.6,
          "Product_Titer": 5.8,
          "Unit": "×10^10 particles/mL",
          "Purity_Metric": 4.20,
          "Status": "Success",
      },
  ])


# 核心动力学计算引擎（自动核算 IVCC、比生长速率 mu、总产量与比生产率 qp）
def compute_kinetics(df_meta, df_ts, df_end):
  summary_rows = []
  ts_enriched_list = []

  for _, m_row in df_meta.iterrows():
    bid = m_row["Batch_ID"]
    sub_ts = (
        df_ts[df_ts["Batch_ID"] == bid].sort_values("Elapsed_Hours").copy()
    )
    if len(sub_ts) > 0:
      sub_ts["Interval_IVCC"] = 0.0
      sub_ts["Specific_Growth_Rate_mu"] = 0.0
      for i in range(1, len(sub_ts)):
        dt_h = (
            sub_ts.iloc[i]["Elapsed_Hours"] - sub_ts.iloc[i - 1]["Elapsed_Hours"]
        )
        dt_d = dt_h / 24.0
        v1 = sub_ts.iloc[i - 1]["VCD"]
        v2 = sub_ts.iloc[i]["VCD"]
        if dt_d > 0:
          sub_ts.iloc[i, sub_ts.columns.get_loc("Interval_IVCC")] = round(
              ((v1 + v2) / 2.0) * dt_d, 3
          )
        if dt_h > 0 and v1 > 0 and v2 > 0:
          sub_ts.iloc[i, sub_ts.columns.get_loc("Specific_Growth_Rate_mu")] = (
              round(np.log(v2 / v1) / dt_h, 4)
          )
      ts_enriched_list.append(sub_ts)
      cum_ivcc = round(sub_ts["Interval_IVCC"].sum(), 3)
      max_vcd = round(sub_ts["VCD"].max(), 2)
      avg_mu = round(sub_ts["Specific_Growth_Rate_mu"].iloc[1:].mean(), 4)
    else:
      cum_ivcc, max_vcd, avg_mu = 0.0, 0.0, 0.0

    sub_end = df_end[df_end["Batch_ID"] == bid]
    if len(sub_end) > 0:
      e_row = sub_end.iloc[0]
      total_yield = round(e_row["Product_Titer"] * e_row["Final_Volume_mL"], 2)
      qp = round(e_row["Product_Titer"] / cum_ivcc, 3) if cum_ivcc > 0 else 0.0
      purity = e_row["Purity_Metric"]
      status = e_row["Status"]
    else:
      total_yield, qp, purity, status = 0.0, 0.0, 0.0, "In Progress"

    summary_rows.append({
        "Batch_ID": bid,
        "细胞株": m_row["Cell_Line"],
        "工艺模式": m_row["Process_Mode"],
        "基础培养基": m_row["Basal_Medium_SKU"],
        "峰值密度(×10^6/mL)": max_vcd,
        "累计IVCC(×10^6 cells·d/mL)": cum_ivcc,
        "平均比生长速率μ(h⁻¹)": avg_mu,
        "总产量(Total Yield)": total_yield,
        "单细胞比生产率qp": qp,
        "纯度/表型指标": purity,
        "批次状态": status,
    })

  df_ts_out = pd.concat(ts_enriched_list, ignore_index=True) if ts_enriched_list else df_ts
  return pd.DataFrame(summary_rows), df_ts_out


with st.sidebar:
  st.header("⚙️ 系统与数据设置")
  api_key = st.text_input(
      "大模型 API Key（留空使用免Key演示模式）", type="password"
  )
  base_url = st.text_input("API Base URL", value="https://deepseek.com")
  model_name = st.text_input("模型名称", value="deepseek-chat")
  st.divider()
  st.markdown("### 📂 实验室 Excel 模板同步")
  uploaded_xlsx = st.file_uploader(
      "上传实验室填好的数据模板 (.xlsx)", type=["xlsx"]
  )
  if uploaded_xlsx is not None:
    try:
      xls = pd.ExcelFile(uploaded_xlsx)
      if "1_静态基线与设计(Metadata)" in xls.sheet_names:
        st.session_state.db_meta = pd.read_excel(
            xls, "1_静态基线与设计(Metadata)"
        )
      if "2_动态过程日志(TimeSeries)" in xls.sheet_names:
        st.session_state.db_ts = pd.read_excel(
            xls, "2_动态过程日志(TimeSeries)"
        )
      if "3_终点收获与评估(Endpoint)" in xls.sheet_names:
        st.session_state.db_end = pd.read_excel(
            xls, "3_终点收获与评估(Endpoint)"
        )
      st.success("✅ 已成功载入 Excel 模板数据！")
    except Exception as e:
      st.error(f"读取 Excel 失败：{e}")


def calculate_osm_and_price(
    base_type, volume_l, minus_list, glucose_mm, hepes_mm, extra_additives
):
  base_osm = 290 if "培养基" in base_type else 285
  base_price_per_l = 320 if "培养基" in base_type else 150
  if "培养基" in base_type:
    osm = base_osm + (glucose_mm - 25.0) * 1.0 + hepes_mm * 1.1
  else:
    osm = base_osm + hepes_mm * 1.1
  nacl_adjust_g = 0.0
  if osm < 280:
    diff = 295 - osm
    nacl_adjust_g = round((diff / 34.2) * volume_l, 2)
    osm = 295.0
  unit_price = (
      base_price_per_l + len(minus_list) * 20 + len(extra_additives) * 45
  )
  if "0.1μm 除颗粒超滤(NTA专用)" in minus_list:
    unit_price += 40
  if volume_l < 5:
    unit_price += 120
  elif volume_l >= 10:
    unit_price *= 0.85
  total_price = round(unit_price * volume_l, 0)
  return round(osm, 1), nacl_adjust_g, round(unit_price, 0), total_price


# 顶部五大功能标签页（完整保留原有AI配液全部功能 + 新增实验室数据模式）
tab0, tab1, tab2, tab3, tab4 = st.tabs([
    "🧬 实验室数据模式与动力学分析",
    "🎛️ 模板微调配液",
    "📄 AI文献提取",
    "💡 AI场景推荐",
    "📊 单批监控与AI迭代",
])

# ================= TAB 0: 实验室数据模式与动力学分析 =================
with tab0:
  st.subheader("1️⃣ 实验室四表关联电子记录本（ELN 数据录入）")
  st.caption(
      "以 Batch_ID 为唯一主键沉淀全过程结构化数据，支持直接双击表格新增或修改记录："
  )

  sub_t1, sub_t2, sub_t3 = st.tabs([
      "📋 表1：静态基线与设计",
      "⏱️ 表2：动态过程时序日志",
      "🎯 表3：终点收获与评估",
  ])
  with sub_t1:
    st.session_state.db_meta = st.data_editor(
        st.session_state.db_meta, num_rows="dynamic", use_container_width=True
    )
  with sub_t2:
    st.session_state.db_ts = st.data_editor(
        st.session_state.db_ts, num_rows="dynamic", use_container_width=True
    )
  with sub_t3:
    st.session_state.db_end = st.data_editor(
        st.session_state.db_end, num_rows="dynamic", use_container_width=True
    )

  st.divider()
  st.subheader("2️⃣ 表4：AI 衍生动力学自动计算与多批次横向对比")
  df_summary, df_ts_calc = compute_kinetics(
      st.session_state.db_meta, st.session_state.db_ts, st.session_state.db_end
  )
  st.dataframe(df_summary, use_container_width=True)

  col_c1, col_c2 = st.columns(2)
  with col_c1:
    st.markdown("**📈 多批次活细胞密度 (VCD) 生长曲线对比**")
    if len(df_ts_calc) > 0:
      piv_vcd = df_ts_calc.pivot_table(
          index="Culture_Day", columns="Batch_ID", values="VCD"
      )
      st.line_chart(piv_vcd)
  with col_c2:
    st.markdown("**🏆 累计 IVCC 与单细胞比生产率 (qp) 对比**")
    if len(df_summary) > 0:
      bar_df = df_summary.set_index("Batch_ID")[[
          "累计IVCC(×10^6 cells·d/mL)",
          "单细胞比生产率qp",
      ]]

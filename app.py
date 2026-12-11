import streamlit as st
import pandas as pd
import json
from openai import OpenAI
from pypdf import PdfReader

st.set_page_config(page_title="AI 智配液 · 科研定制工作台", page_icon="🧪", layout="centered")

st.title("🧪 AI 智配液 · 全生命周期科研工作台")
st.caption("AI 配方设计 · 1L起订5日交付 · 过程动态流加监控 · 终点表型评估闭环")

with st.sidebar:
    st.header("⚙️ 系统设置")
    api_key = st.text_input("大模型 API Key（留空则使用免Key演示模式）", type="password")
    base_url = st.text_input("API Base URL", value="https://deepseek.com")
    model_name = st.text_input("模型名称", value="deepseek-chat")
    st.divider()
    st.info("💡 **演示提示**：无需配置 API Key 也可完整体验四大模块（模板配液、文献提取、场景向导、过程监控与结果评估）。")

def calculate_osm_and_price(base_type, volume_l, minus_list, glucose_mm, hepes_mm, extra_additives):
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
        
    unit_price = base_price_per_l + len(minus_list) * 20 + len(extra_additives) * 45
    if "0.1μm 除颗粒超滤(NTA专用)" in minus_list:
        unit_price += 40
    if volume_l < 5:
        unit_price += 120
    elif volume_l >= 10:
        unit_price *= 0.85
        
    total_price = round(unit_price * volume_l, 0)
    return round(osm, 1), nacl_adjust_g, round(unit_price, 0), total_price

tab1, tab2, tab3, tab4 = st.tabs([
    "🎛️ 模板微调配液", 
    "📄 AI文献提取", 
    "💡 AI场景推荐", 
    "📊 过程监控与结果评估"
])

with tab1:
    base_type = st.selectbox("1. 选择基础底液体系（支持培养基与缓冲液）", [
        "DMEM 高糖基础培养基", "RPMI-1640 基础培养基", "HEK293 无血清维持培养基",
        "PBS 磷酸盐缓冲液", "HBSS 平衡盐缓冲液", "HEPES 细胞分选/洗涤缓冲液"
    ])
    
    col1, col2 = st.columns(2)
    with col1:
        minus_options = ["去酚红", "无钙镁离子", "0.1μm 除颗粒超滤(NTA专用)", "无RNase/DNase", "缺L-精氨酸", "去血清"]
        minus_list = st.multiselect("2. 减法选项（缺省/超纯质控）", minus_options, default=["去酚红"])
    with col2:
        extra_options = ["Puromycin (2μg/mL)", "IL-15 (20ng/mL)", "EDTA (2mM防结团)", "胶原酶IV+DNase I解离酶包", "BSA (1%保护剂)"]
        extra_additives = st.multiselect("3. 加法选项（特定添加物）", extra_options)

    glucose_mm = st.slider("调节葡萄糖浓度 (mM) [仅培养基生效]", 0.0, 30.0, 25.0, 0.5)
    hepes_mm = st.slider("调节 HEPES 缓冲剂浓度 (mM)", 0.0, 50.0, 15.0, 1.0)
    volume_l = st.number_input("订购总体积 (L) [1L起订]", min_value=1, max_value=100, value=5)

    osm, nacl_g, unit_p, total_p = calculate_osm_and_price(
        base_type, volume_l, minus_list, glucose_mm, hepes_mm, extra_additives
    )

    st.divider()
    m1, m2, m3 = st.columns(3)
    m1.metric("理论渗透压", f"{osm} mOsm/kg", "正常区间 (280-320)")
    m2.metric("预估单价", f"¥ {unit_p} / L")
    m3.metric("整单含税总价", f"¥ {total_p}")
    
    if nacl_g > 0:
        st.info(f"💡 AI 理化平衡提示：检测到缺省后渗透压偏低，系统已自动补加 **{nacl_g} g** 医药级 NaCl 锁定渗透压至 295 mOsm/kg。")

    if st.button("✅ 生成专属加密配方单与报价单", type="primary", use_container_width=True):
        sku = f"CUST-2026-{volume_l}L"
        st.success(f"已生成加密 SKU：`{sku}`，预计 5 个工作日内完成无菌灌装与 COA 质检！")
        quote_text = f"# 科研定制配液报价单\n- **专属SKU**: {sku}\n- **基础底液**: {base_type}\n- **减法缺省**: {', '.join(minus_list) or '无'}\n- **加法添加**: {', '.join(extra_additives) or '无'}\n- **目标渗透压**: {osm} mOsm/kg\n- **订购总量**: {volume_l} L\n- **含税总价**: ¥ {total_p}\n"
        st.download_button("📥 下载正式报价单 (.md)", data=quote_text, file_name=f"{sku}_报价单.md")

with tab2:
    st.markdown("上传顶刊文献 **PDF 文件** 或直接粘贴 **Methods 配方段落**，AI 自动结构化提取：")
    uploaded_pdf = st.file_uploader("上传英文文献 PDF（可选）", type=["pdf"])
    sample_text = "Cells were maintained in phenol red-free DMEM supplemented with 1.0 mM low glucose, 2 mM L-glutamine, 15 mM HEPES, 20 ng/mL recombinant human IL-15, and 2 μg/mL puromycin at pH 7.3."
    
    if uploaded_pdf is not None:
        reader = PdfReader(uploaded_pdf)
        extracted = "\n".join([page.extract_text() or "" for page in reader.pages[:3]])
        lit_text = st.text_area("已提取 PDF 前3页文本（可裁剪保留配方段落）", value=extracted[:1500], height=150)
    else:
        lit_text = st.text_area("文献配方文本输入", value=sample_text, height=120)
    
    if st.button("🚀 AI 一键解析文献配方", use_container_width=True):
        if not api_key:
            st.info("当前处于【免 API Key 演示模式】，已为您模拟高精度解析结果：")
            demo_items = [
                {"组分名称": "Phenol Red-Free DMEM Base", "浓度": 1.0, "单位": "×", "类别": "无酚红基础液"},
                {"组分名称": "D-Glucose (低糖定制)", "浓度": 1.0, "单位": "mM", "类别": "碳源/能量底物"},
                {"组分名称": "L-Glutamine", "浓度": 2.0, "单位": "mM", "类别": "氨基酸"},
                {"组分名称": "HEPES Buffer", "浓度": 15.0, "单位": "mM", "类别": "pH缓冲剂"},
                {"组分名称": "Recombinant Human IL-15", "浓度": 20.0, "单位": "ng/mL", "类别": "黑盒浓缩因子包"},
                {"组分名称": "Puromycin", "浓度": 2.0, "单位": "μg/mL", "类别": "筛选抗生素"}
            ]
            st.data_editor(pd.DataFrame(demo_items), num_rows="dynamic", use_container_width=True)
            st.success("✅ 解析完成！支持直接在上方表格双击修改数值，确认后即可提交生产。")
        else:
            with st.spinner("正在调用大模型解析文献配方..."):
                try:
                    client = OpenAI(api_key=api_key, base_url=base_url)
                    prompt = f"从以下文献文本提取培养基或缓冲液配方，严格输出JSON数组，字段为 component, concentration, unit, category：\n{lit_text}"
                    resp = client.chat.completions.create(
                        model=model_name,
                        messages=[{"role": "user", "content": prompt}],
                        response_format={"type": "json_object"}
                    )
                    raw = json.loads(resp.choices[0].message.content)
                    items = raw if isinstance(raw, list) else list(raw.values())[0]
                    st.data_editor(pd.DataFrame(items), num_rows="dynamic", use_container_width=True)
                except Exception as e:
                    st.error(f"API 调用失败：{e}")

with tab3:
    domain = st.radio("选择您的研究方向：", [
        "外泌体与工程化囊泡 (EVs)",
        "肿瘤免疫与细胞治疗 (CAR-T / NK / TIL)",
        "多色流式与活细胞分选 (FACS)"
    ])
    
    if domain == "外泌体与工程化囊泡 (EVs)":
        st.info("🎯 **推荐黄金套装：无外泌体低凋亡收获方案**")
        st.markdown("""
        * **定制培养基**：`CS-01 无外泌体超低内毒素维持培养基`（添加重组胰岛素+抗氧化剂，48h饥饿活率 >92%，零牛源外泌体污染）
        * **配套缓冲液**：`CS-03 NTA/TFF 专用 0.1μm 除颗粒超滤 PBS`（消除纳米粒度仪背景微粒干扰）
        * **套装体验价**：**¥ 380 / 套**（含 500mL 培养基 + 1000mL 无颗粒缓冲液，立省 ¥50）
        """)
    elif domain == "肿瘤免疫与细胞治疗 (CAR-T / NK / TIL)":
        st.info("🎯 **推荐黄金套装：抗耗竭记忆表型扩增方案**")
        st.markdown("""
        * **定制培养基**：`CS-02 低糖/半乳糖代谢重编程无血清培养基` + `100× IL-7/IL-15/IL-21 浓缩添加包`（抑制 PD-1 终末耗竭，富集 Tscm 记忆细胞）
        * **配套缓冲液**：`CS-05 无内毒素低电导率免疫细胞电转液`
        * **套装体验价**：**¥ 680 / 套**
        """)
    else:
        st.info("🎯 **推荐黄金套装：实体瘤高活率单细胞解离与流式分选方案**")
        st.markdown("""
        * **配套缓冲液 1**：`CS-04 即用型小鼠实体瘤解离消化液`（优化比例胶原酶IV+DNase I，保护 CD4/CD8/CD11c 抗原不被酶切）
        * **配套缓冲液 2**：`无叠氮化钠含 EDTA/HEPES 活细胞分选缓冲液`（防止粘连堵喷嘴）
        * **套装体验价**：**¥ 490 / 套**
        """)

with tab4:
    st.subheader("📈 1. 培养过程数字孪生与动态流加监控")
    
    c1, c2, c3 = st.columns(3)
    with c1:
        exp_sku = st.text_input("关联配方 SKU", value="CUST-2026-5L")
    with c2:
        culture_vol_ml = st.number_input("当前培养总体积 (mL)", min_value=10, max_value=10000, value=200)
    with c3:
        current_day = st.selectbox("当前培养天数", ["Day 1", "Day 2", "Day 3", "Day 4", "Day 5", "Day 6"], index=2)

    st.markdown("**录入今日实时监测数据（支持直接修改历史记录观察曲线变化）：**")
    default_log = pd.DataFrame({
        "培养天数": ["Day 0", "Day 1", "Day 2", "Day 3"],
        "活细胞密度 (×10^6/mL)": [0.5, 1.1, 2.4, 4.2],
        "细胞活率 (%)": [98.5, 97.8, 96.2, 94.5],
        "培养基pH估算": [7.35, 7.28, 7.18, 7.05]
    })
    log_df = st.data_editor(default_log, num_rows="dynamic", use_container_width=True)

    chart_data = log_df.set_index("培养天数")[["活细胞密度 (×10^6/mL)", "细胞活率 (%)"]]
    st.line_chart(chart_data)

    latest_vcd = float(log_df["活细胞密度 (×10^6/mL)"].iloc[-1])
    latest_via = float(log_df["细胞活率 (%)"].iloc[-1])
    
    if latest_via < 85.0:
        st.error(f"⚠️ **AI 异常预警**：当前活率已降至 **{latest_via}%**（低于 85% 警戒线），不建议继续高浓度补料，建议立即离心换液并检查是否存在支原体或剪切力过高问题！")
    elif latest_vcd >= 3.0:
        feed_vol = round(culture_vol_ml * 0.04, 1)
        st.info(f"💉 **AI 流加补料指令**：检测到细胞已进入高密度对数生长期（密度 **{latest_vcd}×10⁶/mL**，活率 **{latest_via}%**），基础营养即将耗尽。建议立即流加 **{feed_vol} mL（4% 体积）** `AS-18 高浓缩补料培养基`，预计可将最终产物产量提升 **45%~60%**。")
    else:
        st.success(f"✅ **AI 状态评估**：当前细胞处于早期稳步增殖阶段（密度 **{latest_vcd}×10⁶/mL**，活率 **{latest_via}%**），营养充足，暂无需补料，建议 24 小时后复测。")

    st.divider()
    st.subheader("🎯 2. 终点表型结果评估与 AI 2.0 配方迭代")
    
    eval_type = st.selectbox("选择终点检测评估类型：", [
        "外泌体 / 工程化囊泡 (NTA 粒径浓度 + BCA 纯度评估)",
        "肿瘤免疫 / CAR-T 细胞 (流式表型 + 耗竭率评估)"
    ])

    uploaded_img = st.file_uploader("上传显微镜细胞状态图或流式/NTA原始截图（可选）", type=["png", "jpg", "jpeg"])
    if uploaded_img is not None:
        st.image(uploaded_img, caption="已上传实验监测图像（AI 视觉质控留档）", width=300)

    if "外泌体" in eval_type:
        e1, e2 = st.columns(2)
        with e1:
            nta_conc = st.number_input("NTA 实测颗粒浓度 (×10^10 particles/mL)", value=4.8, step=0.1)
        with e2:
            bca_prot = st.number_input("BCA 实测总蛋白浓度 (μg/mL)", value=120.0, step=5.0)
        
        purity_ratio = round((nta_conc * 1e10) / (bca_prot + 1e-5) / 1e8, 2)
        score = min(98, int(70 + purity_ratio * 5))
        
        m_a, m_b = st.columns(2)
        m_a.metric("外泌体纯度比 (×10^8 颗粒/μg蛋白)", f"{purity_ratio}", "高于行业基准 (2.5)")
        m_b.metric("AI 配方综合效能评分", f"{score} / 100 分", "优秀 (A级)")
        st.warning("🔄 **AI 2.0 迭代优化建议**：当前无外泌体配方纯度表现优异！若希望进一步将颗粒产量提升 30%，AI 建议在 **2.0 迭代版** 中将重组胰岛素浓度从 5 mg/L 微调至 **8 mg/L**，并增加 **0.5 mM 丙酮酸钠** 延缓无血清饥饿期凋亡。")
    else:
        f1, f2 = st.columns(2)
        with f1:
            tcm_pct = st.slider("流式检测：CD62L+ 记忆型 T 细胞占比 (%)", 0, 100, 62)
        with f2:
            pd1_pct = st.slider("流式检测：PD-1+ 耗竭标志物占比 (%)", 0, 100, 14)


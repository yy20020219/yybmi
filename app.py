import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime
import io

def init_session_state():
    if 'history' not in st.session_state:
        st.session_state.history = []
    if 'current_bmi' not in st.session_state:
        st.session_state.current_bmi = None
    if 'current_category' not in st.session_state:
        st.session_state.current_category = None

def calculate_bmi(weight, height):
    return weight / (height ** 2)

def get_bmi_category(bmi, age, gender):
    if bmi < 18.5:
        return "体重过低"
    elif 18.5 <= bmi < 24.0:
        return "正常范围"
    elif 24.0 <= bmi < 28.0:
        return "超重"
    else:
        return "肥胖"

def get_category_color(category):
    if category == "体重过低":
        return "#FFA500"  # 黄色
    elif category == "正常范围":
        return "#008000"  # 绿色
    elif category == "超重":
        return "#FF8C00"  # 橙色
    else:
        return "#FF0000"  # 红色

def get_health_advice(category, age, gender):
    advice = {
        "体重过低": {
            "饮食": [
                "每日增加500-1000千卡的热量摄入",
                "选择高蛋白食物：鸡胸肉、鱼类、鸡蛋、豆制品",
                "增加健康脂肪：坚果、橄榄油、牛油果",
                "每天5-6餐，少量多餐",
                "两餐之间添加健康零食：酸奶、水果、坚果"
            ],
            "运动": [
                "进行力量训练，每周3-4次",
                "重点练习大肌群：深蹲、卧推、硬拉",
                "每次训练45-60分钟",
                "避免过度有氧运动",
                "保证充足的休息和恢复时间"
            ],
            "生活方式": [
                "保证每天7-9小时的睡眠",
                "减少压力，避免过度焦虑",
                "定期体检，排除潜在健康问题",
                "戒烟限酒",
                "保持积极的心态"
            ]
        },
        "正常范围": {
            "饮食": [
                "保持均衡饮食，各类营养素比例适当",
                "每天摄入足够的蔬菜和水果",
                "选择全谷物而非精制谷物",
                "控制添加糖和饱和脂肪的摄入",
                "适量饮水，每天1500-2000ml"
            ],
            "运动": [
                "每周至少150分钟中等强度有氧运动",
                "每周2-3次力量训练",
                "选择自己喜欢的运动方式，坚持下去",
                "避免久坐，每小时起身活动5分钟",
                "尝试新的运动，保持兴趣"
            ],
            "生活方式": [
                "保持规律作息",
                "定期体检，监控健康状况",
                "管理压力，保持心理平衡",
                "戒烟限酒",
                "保持积极的社交关系"
            ]
        },
        "超重": {
            "饮食": [
                "每天减少300-500千卡的热量摄入",
                "控制碳水化合物的摄入量",
                "增加蔬菜和膳食纤维的摄入",
                "选择低GI（血糖指数）食物",
                "避免高热量饮料和零食"
            ],
            "运动": [
                "每周至少150-300分钟中等强度有氧运动",
                "结合力量训练，增加肌肉量",
                "每天步行10000步",
                "尝试HIIT（高强度间歇训练）",
                "增加日常活动量"
            ],
            "生活方式": [
                "记录饮食和运动情况",
                "设置合理的减重目标（每周0.5-1kg）",
                "寻求家人和朋友的支持",
                "避免情绪性进食",
                "定期监测体重变化"
            ]
        },
        "肥胖": {
            "饮食": [
                "在医生或营养师指导下进行饮食控制",
                "每天减少500-1000千卡的热量摄入",
                "采用高蛋白、低碳水化合物的饮食模式",
                "严格控制添加糖和精制碳水化合物",
                "分小份进食，细嚼慢咽"
            ],
            "运动": [
                "在医生指导下开始运动计划",
                "从低强度运动开始，逐渐增加",
                "每周至少150分钟中等强度有氧运动",
                "结合力量训练，保护关节",
                "避免对关节造成过大压力的运动"
            ],
            "生活方式": [
                "寻求专业医疗帮助",
                "定期体检，监测相关健康指标",
                "了解肥胖相关的健康风险",
                "考虑加入支持小组",
                "保持耐心和决心，长期坚持"
            ]
        }
    }
    
    return advice.get(category, advice["正常范围"])

def get_age_gender_advice(age, gender, category):
    advice = []
    
    if age >= 65:
        advice.append("【老年人特别建议】")
        if category == "体重过低":
            advice.append("• 老年人BMI可适当放宽，建议保持在20-26之间")
            advice.append("• 注意防止肌肉减少症，增加蛋白质摄入")
        elif category == "正常范围":
            advice.append("• 保持当前体重，注意营养均衡")
            advice.append("• 定期进行骨密度检查")
        else:
            advice.append("• 减重速度不宜过快，每月不超过2kg")
            advice.append("• 注意保护关节，选择低冲击运动")
    
    if gender == "男":
        if category in ["超重", "肥胖"]:
            advice.append("【男性特别建议】")
            advice.append("• 注意腹部脂肪堆积，这是心血管疾病的危险因素")
            advice.append("• 增加力量训练，保持肌肉量")
    else:
        if category == "体重过低":
            advice.append("【女性特别建议】")
            advice.append("• 注意月经周期是否正常，体重过低可能影响生育")
            advice.append("• 确保摄入足够的铁和钙")
    
    return advice

def add_to_history(height, weight, age, gender, bmi, category):
    record = {
        "日期": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "身高(m)": round(height, 2),
        "体重(kg)": round(weight, 1),
        "年龄": age,
        "性别": gender,
        "BMI": round(bmi, 1),
        "分类": category
    }
    st.session_state.history.append(record)

def export_to_csv():
    if not st.session_state.history:
        return None
    
    df = pd.DataFrame(st.session_state.history)
    csv = df.to_csv(index=False, encoding='utf-8-sig')
    return csv

def import_from_csv(uploaded_file):
    try:
        df = pd.read_csv(uploaded_file, encoding='utf-8-sig')
        required_columns = ["日期", "身高(m)", "体重(kg)", "年龄", "性别", "BMI", "分类"]
        
        if all(col in df.columns for col in required_columns):
            records = df.to_dict('records')
            st.session_state.history = records
            return True, "数据导入成功！"
        else:
            return False, "CSV文件格式不正确，请确保包含必要的列。"
    except Exception as e:
        return False, f"导入失败：{str(e)}"

def plot_bmi_trend():
    if not st.session_state.history:
        return None
    
    df = pd.DataFrame(st.session_state.history)
    df['日期'] = pd.to_datetime(df['日期'])
    df = df.sort_values('日期')
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=df['日期'],
        y=df['BMI'],
        mode='lines+markers',
        name='BMI变化',
        line=dict(color='#1E90FF', width=3),
        marker=dict(size=8, color='#1E90FF'),
        hovertemplate='日期: %{x}<br>BMI: %{y:.1f}<extra></extra>'
    ))
    
    fig.add_shape(
        type="rect",
        x0=df['日期'].min(),
        y0=18.5,
        x1=df['日期'].max(),
        y1=24.0,
        fillcolor="rgba(0, 255, 0, 0.1)",
        line=dict(color="rgba(0, 255, 0, 0.5)", width=2),
        layer="below"
    )
    
    fig.add_hline(y=18.5, line=dict(color='#FFA500', width=2, dash='dash'), 
                  annotation_text="体重过低阈值 (18.5)", annotation_position="top left")
    fig.add_hline(y=24.0, line=dict(color='#FF8C00', width=2, dash='dash'),
                  annotation_text="超重阈值 (24.0)", annotation_position="top left")
    fig.add_hline(y=28.0, line=dict(color='#FF0000', width=2, dash='dash'),
                  annotation_text="肥胖阈值 (28.0)", annotation_position="top left")
    
    fig.update_layout(
        title='BMI变化趋势图',
        xaxis_title='日期/时间',
        yaxis_title='BMI值',
        yaxis_range=[15, 35],
        template='plotly_white',
        hovermode='x unified',
        showlegend=True
    )
    
    return fig

def main():
    init_session_state()
    
    st.set_page_config(
        page_title="yybmi - 个性化BMI健康管理工具",
        page_icon="🏥",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        color: #1E90FF;
        text-align: center;
        margin-bottom: 2rem;
    }
    .result-box {
        padding: 1.5rem;
        border-radius: 10px;
        text-align: center;
        margin: 1rem 0;
    }
    .advice-section {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
    .stButton>button {
        background-color: #1E90FF;
        color: white;
        border-radius: 5px;
        padding: 0.5rem 1rem;
        border: none;
    }
    .stButton>button:hover {
        background-color: #0077CC;
    }
    </style>
    """, unsafe_allow_html=True)
    
    st.markdown('<h1 class="main-header">🏥 yybmi - 个性化BMI健康管理工具</h1>', unsafe_allow_html=True)
    
    with st.sidebar:
        st.header("📝 用户信息输入")
        
        unit_option = st.radio("身高单位", ["厘米(cm)", "米(m)"])
        
        if unit_option == "厘米(cm)":
            height_cm = st.number_input("身高", min_value=50.0, max_value=250.0, value=170.0, step=0.1)
            height = height_cm / 100
        else:
            height = st.number_input("身高", min_value=0.5, max_value=2.5, value=1.70, step=0.01)
        
        weight = st.number_input("体重(kg)", min_value=10.0, max_value=300.0, value=70.0, step=0.1)
        
        age = st.number_input("年龄", min_value=1, max_value=120, value=30, step=1)
        
        gender = st.radio("性别", ["男", "女"])
        
        calculate_button = st.button("计算BMI", use_container_width=True)
        
        st.markdown("---")
        st.header("📊 数据管理")
        
        # 自定义CSS样式，使按钮和文件上传器样式一致
        st.markdown("""
        <style>
        /* 统一按钮样式 */
        .stButton > button {
            background-color: #1E90FF !important;
            color: white !important;
            border-radius: 5px !important;
            padding: 0.5rem 1rem !important;
            border: none !important;
            font-weight: 500 !important;
            width: 100% !important;
        }
        .stButton > button:hover {
            background-color: #0077CC !important;
        }
        
        /* 文件上传器容器样式 */
        .stFileUploader {
            width: 100% !important;
        }
        
        /* 文件上传器按钮样式 */
        .stFileUploader > section > button {
            background-color: #1E90FF !important;
            color: white !important;
            border-radius: 5px !important;
            padding: 0.5rem 1rem !important;
            border: none !important;
            font-weight: 500 !important;
            width: 100% !important;
        }
        .stFileUploader > section > button:hover {
            background-color: #0077CC !important;
        }
        
        /* 文件上传器文本样式 */
        .stFileUploader > section > div {
            color: #333 !important;
        }
        </style>
        """, unsafe_allow_html=True)
        
        # 创建两列布局，使导出和导入按钮并排显示
        col1, col2 = st.columns(2)
        
        with col1:
            # 导出数据按钮
            export_button = st.button("导出数据", use_container_width=True, key="export_button")
            
            if export_button:
                csv = export_to_csv()
                if csv:
                    st.download_button(
                        label="下载CSV文件",
                        data=csv,
                        file_name=f"yybmi_records_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv",
                        use_container_width=True
                    )
                else:
                    st.warning("没有数据可导出")
        
        with col2:
            # 导入数据部分
            uploaded_file = st.file_uploader(
                "导入数据", 
                type="csv",
                label_visibility="visible",
                help="支持导出的CSV格式文件"
            )
            
            if uploaded_file is not None:
                success, message = import_from_csv(uploaded_file)
                if success:
                    st.success(message)
                else:
                    st.error(message)
    
    if calculate_button:
        if height < 0.5 or height > 2.5:
            st.error("身高范围应在0.5-2.5米（或50-250厘米）之间")
        elif weight < 10 or weight > 300:
            st.error("体重范围应在10-300公斤之间")
        elif age < 1 or age > 120:
            st.error("年龄范围应在1-120岁之间")
        else:
            bmi = calculate_bmi(weight, height)
            category = get_bmi_category(bmi, age, gender)
            
            st.session_state.current_bmi = bmi
            st.session_state.current_category = category
            
            add_to_history(height, weight, age, gender, bmi, category)
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.header("📊 BMI计算结果")
        
        if st.session_state.current_bmi is not None:
            color = get_category_color(st.session_state.current_category)
            
            st.markdown(f"""
            <div class="result-box" style="background-color: {color}; color: white;">
                <h2>您的BMI值</h2>
                <h1 style="font-size: 3rem; margin: 0;">{st.session_state.current_bmi:.1f}</h1>
                <h3>分类：{st.session_state.current_category}</h3>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown(f"""
            <div style="display: flex; justify-content: space-between; margin-top: 1rem;">
                <div style="text-align: center; padding: 0.5rem; background-color: #FFA500; color: white; border-radius: 5px; flex: 1; margin: 0 0.25rem;">
                    <strong>体重过低</strong><br>BMI < 18.5
                </div>
                <div style="text-align: center; padding: 0.5rem; background-color: #008000; color: white; border-radius: 5px; flex: 1; margin: 0 0.25rem;">
                    <strong>正常范围</strong><br>18.5 ≤ BMI < 24.0
                </div>
                <div style="text-align: center; padding: 0.5rem; background-color: #FF8C00; color: white; border-radius: 5px; flex: 1; margin: 0 0.25rem;">
                    <strong>超重</strong><br>24.0 ≤ BMI < 28.0
                </div>
                <div style="text-align: center; padding: 0.5rem; background-color: #FF0000; color: white; border-radius: 5px; flex: 1; margin: 0 0.25rem;">
                    <strong>肥胖</strong><br>BMI ≥ 28.0
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.info("请在左侧输入您的信息并点击'计算BMI'按钮")
    
    with col2:
        st.header("💡 健康建议")
        
        if st.session_state.current_bmi is not None:
            advice = get_health_advice(
                st.session_state.current_category,
                age,
                gender
            )
            
            age_gender_advice = get_age_gender_advice(
                age,
                gender,
                st.session_state.current_category
            )
            
            if age_gender_advice:
                st.markdown('<div class="advice-section">', unsafe_allow_html=True)
                st.subheader("📋 个性化建议")
                for item in age_gender_advice:
                    st.write(item)
                st.markdown('</div>', unsafe_allow_html=True)
            
            for category, items in advice.items():
                st.markdown(f'<div class="advice-section">', unsafe_allow_html=True)
                st.subheader(f"🍎 {category}建议")
                for item in items:
                    st.write(f"• {item}")
                st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.info("计算BMI后将显示个性化健康建议")
    
    st.markdown("---")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.header("📈 BMI变化趋势图")
        
        fig = plot_bmi_trend()
        if fig:
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("暂无历史数据，计算BMI后将显示趋势图")
    
    with col2:
        st.header("📋 历史记录")
        
        if st.session_state.history:
            df = pd.DataFrame(st.session_state.history)
            
            col1, col2 = st.columns([1, 1])
            with col1:
                date_filter = st.date_input(
                    "选择日期范围",
                    value=[pd.to_datetime(df['日期']).min().date(), pd.to_datetime(df['日期']).max().date()]
                )
            
            if len(date_filter) == 2:
                start_date, end_date = date_filter
                df['日期'] = pd.to_datetime(df['日期'])
                filtered_df = df[(df['日期'].dt.date >= start_date) & (df['日期'].dt.date <= end_date)]
                
                st.dataframe(
                    filtered_df.sort_values('日期', ascending=False),
                    use_container_width=True,
                    hide_index=True
                )
                
                st.write(f"共 {len(filtered_df)} 条记录")
        else:
            st.info("暂无历史记录，计算BMI后将自动保存记录")

if __name__ == "__main__":
    main()
"""
宜丰工业园区风险评估 - 结果保存脚本
"""
import pandas as pd
import numpy as np
import os
from datetime import datetime

# 配置
DATA_FILE = r"C:\Users\ASUS\Desktop\宜丰工业园区数据提取.xlsx"
OUTPUT_DIR = r"C:\Users\ASUS\Desktop\快刊_宜丰实验\outputs"

os.makedirs(OUTPUT_DIR, exist_ok=True)

# 加载数据
xl = pd.ExcelFile(DATA_FILE)
data = {sheet: pd.read_excel(xl, sheet_name=sheet) for sheet in xl.sheet_names}

# 风险源强度计算
companies = data['企业信息'].copy()
emergency_pools = data['企业事故应急池'].copy()

risk_weights = {'重大': 5, '较大': 3, '一般': 1}
companies['风险权重'] = companies['环境风险等级'].map(risk_weights)

# 使用正确的列名
emergency_pools['总应急空间'] = (
    emergency_pools['事故应急池(m³)'].fillna(0) +
    emergency_pools['初期雨水池/收集池(m³)'].fillna(0)
)
risk_df = companies.merge(
    emergency_pools[['企业名称', '总应急空间']],
    on='企业名称', how='left'
)
risk_df['总应急空间'] = risk_df['总应急空间'].fillna(0)
risk_df['状态系数'] = risk_df['状态'].apply(lambda x: 1 if x == '投产' else 0.3)
risk_df['RSI'] = risk_df['风险权重'] * np.log1p(risk_df['总应急空间']) * risk_df['状态系数']

# SCRI计算
sensitive = data['下游敏感目标'].copy()
sensitive['基础脆弱性'] = sensitive['类型'].apply(
    lambda x: 10 if '饮用水' in str(x) else 5
)
max_dist = sensitive['与园区距离(km)'].max()
sensitive['距离衰减'] = 1 - (sensitive['与园区距离(km)'] / max_dist) * 0.5
sensitive['VI'] = sensitive['基础脆弱性'] * sensitive['距离衰减']

outlets = data['公共雨水排口'].copy()
scri_results = []
for _, outlet in outlets.iterrows():
    companies_match = risk_df[risk_df['企业名称'].str.contains(
        '|'.join(outlet['接纳企业/道路'].split('、')), na=False
    )]
    total_rsi = companies_match['RSI'].sum() if len(companies_match) > 0 else 0
    min_dist = sensitive['与园区距离(km)'].min()
    distance_factor = np.exp(-min_dist / 50)
    scri = total_rsi * distance_factor
    scri_results.append({
        '排口名称': outlet['名称'],
        'SCRI': scri,
        '排放去向': outlet['排放去向']
    })
scri_df = pd.DataFrame(scri_results).sort_values('SCRI', ascending=False)

# ERPI计算
erpi_data = scri_df.copy()
outlet_company_count = {
    row['名称']: len(row['接纳企业/道路'].split('、'))
    for _, row in data['公共雨水排口'].iterrows()
}
erpi_data['暴露企业数'] = erpi_data['排口名称'].map(outlet_company_count).fillna(1)
erpi_data['暴露度'] = erpi_data['暴露企业数'] / erpi_data['暴露企业数'].max()
erpi_data['响应难度'] = 0.5

weights = {'risk': 0.4, 'exposure': 0.35, 'response_difficulty': 0.25}
scri_norm = (erpi_data['SCRI'] - erpi_data['SCRI'].min()) / (
    erpi_data['SCRI'].max() - erpi_data['SCRI'].min() + 1e-6
)
erpi_data['ERPI'] = (
    weights['risk'] * scri_norm +
    weights['exposure'] * erpi_data['暴露度'] +
    weights['response_difficulty'] * erpi_data['响应难度']
)
erpi_data['ERPI等级'] = pd.cut(
    erpi_data['ERPI'], bins=[0, 0.4, 0.7, 1.0],
    labels=['三级常规巡查区', '二级快速预警区', '一级重点响应区']
)

# 模型对比数据
model_results = pd.DataFrame({
    '模型': ['Linear Regression', 'Random Forest', 'Gradient Boosting'],
    'R2均值': [0.986, 0.733, 0.772],
    'R2标准差': [0.012, 0.308, 0.234],
    '说明': ['基准模型', '集成学习', '集成学习']
})

# 特征重要性
importance_df = pd.DataFrame({
    '特征': ['风险权重', '总应急空间', '状态系数'],
    '与RSI相关性': [
        abs(np.corrcoef(risk_df['风险权重'].values, risk_df['RSI'].values)[0, 1]),
        abs(np.corrcoef(risk_df['总应急空间'].values, risk_df['RSI'].values)[0, 1]),
        abs(np.corrcoef(risk_df['状态系数'].values, risk_df['RSI'].values)[0, 1])
    ]
}).sort_values('与RSI相关性', ascending=False)

# 保存结果
timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
output_file = os.path.join(OUTPUT_DIR, f'宜丰工业园区分析结果_{timestamp}.xlsx')

with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
    risk_df.to_excel(writer, sheet_name='风险源强度', index=False)
    scri_df.to_excel(writer, sheet_name='SCRI指数', index=False)
    erpi_data.to_excel(writer, sheet_name='ERPI分区', index=False)
    model_results.to_excel(writer, sheet_name='模型对比', index=False)
    importance_df.to_excel(writer, sheet_name='特征重要性', index=False)
    sensitive.to_excel(writer, sheet_name='敏感目标脆弱性', index=False)

print(f"结果已保存: {output_file}")
print("\n" + "=" * 60)
print("实验结果汇总")
print("=" * 60)
print(f"\n【高风险企业 Top 5】")
for _, row in risk_df.nlargest(5, 'RSI').iterrows():
    print(f"  {row['企业名称']}: RSI = {row['RSI']:.2f}")

print(f"\n【高风险排口 Top 3】")
for _, row in scri_df.head(3).iterrows():
    print(f"  {row['排口名称']}: SCRI = {row['SCRI']:.2f}")

print(f"\n【ERPI应急优先级分区】")
erpi_sorted = erpi_data[['排口名称', 'ERPI', 'ERPI等级']].sort_values('ERPI', ascending=False)
for _, row in erpi_sorted.iterrows():
    print(f"  {row['排口名称']}: ERPI = {row['ERPI']:.3f} -> {row['ERPI等级']}")

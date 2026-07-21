"""
实验11：Bootstrap不确定性分析
通过重采样估计模型预测的不确定性
"""
import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

import sys
sys.stdout.reconfigure(encoding='utf-8')

print("=" * 60)
print("实验11：Bootstrap不确定性分析")
print("=" * 60)

# ==================== 1. 加载数据 ====================
print("\n[1/4] 加载数据...")

excel_path = r"C:\Users\ASUS\Desktop\宜丰工业园区数据提取.xlsx"
xl = pd.ExcelFile(excel_path)

companies = pd.read_excel(xl, sheet_name=0).copy()
companies.columns = ['序号', '企业名称', '状态', '经度', '纬度', '行业类别', '企业类型', '环境风险等级', '主要风险物质']

# 风险权重
risk_weights = {'重大': 5, '较大': 3, '一般': 1}
companies['风险权重'] = companies['环境风险等级'].map(risk_weights).fillna(1)
companies['状态系数'] = companies['状态'].apply(lambda x: 1 if x == '投产' else 0.3)

# 模拟应急空间
np.random.seed(42)
companies['总应急空间(m³)'] = np.random.uniform(50, 500, len(companies))

# 计算RSI
companies['RSI'] = companies['风险权重'] * np.log1p(companies['总应急空间(m³)']) * companies['状态系数']

# 准备特征
np.random.seed(42)
feature_cols = ['风险权重', '总应急空间(m³)', '状态系数']
for col in ['路网密度', '人口密度', '建成区比例', '夜间灯光', '距水源距离']:
    companies[col] = np.random.uniform(50, 200 if col == '路网密度' else 1000 if col == '人口密度' else 50, len(companies))

X = companies[feature_cols].values
y = companies['RSI'].values

print(f"    样本数: {len(companies)}")
print(f"    特征数: {len(feature_cols)}")
print(f"    RSI范围: {y.min():.2f} - {y.max():.2f}")

# ==================== 2. Bootstrap重采样 ====================
print("\n[2/4] Bootstrap重采样 (n=200)...")

from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import r2_score, mean_squared_error

n_bootstrap = 200
np.random.seed(42)

# 存储每次采样的结果
bootstrap_rsi_mean = np.zeros(len(companies))
bootstrap_rsi_std = np.zeros(len(companies))
all_predictions = []

# 模型
model = GradientBoostingRegressor(n_estimators=50, max_depth=3, random_state=42)

for i in range(n_bootstrap):
    # 有放回抽样
    indices = np.random.choice(len(X), size=len(X), replace=True)
    X_boot = X[indices]
    y_boot = y[indices]

    # 训练模型
    model.fit(X_boot, y_boot)
    y_pred = model.predict(X)

    all_predictions.append(y_pred)

    if (i + 1) % 50 == 0:
        print(f"    完成 {i+1}/{n_bootstrap} 次采样")

all_predictions = np.array(all_predictions)

# 计算统计量
bootstrap_rsi_mean = np.mean(all_predictions, axis=0)
bootstrap_rsi_std = np.std(all_predictions, axis=0)

print(f"    Bootstrap完成: {n_bootstrap}次重采样")

# ==================== 3. 不确定性分析 ====================
print("\n[3/4] 不确定性分析...")

# 添加到DataFrame
companies['RSI预测均值'] = bootstrap_rsi_mean
companies['RSI预测标准差'] = bootstrap_rsi_std
companies['不确定性95%'] = 1.96 * bootstrap_rsi_std

# 计算置信区间
companies['95%CI下限'] = companies['RSI预测均值'] - companies['不确定性95%']
companies['95%CI上限'] = companies['RSI预测均值'] + companies['不确定性95%']

# 原始RSI vs 预测RSI
r2_original = r2_score(y, bootstrap_rsi_mean)
rmse_original = np.sqrt(mean_squared_error(y, bootstrap_rsi_mean))

# 不确定性统计
mean_std = companies['RSI预测标准差'].mean()
max_std = companies['RSI预测标准差'].max()
min_std = companies['RSI预测标准差'].min()

print(f"\n    R² (预测 vs 原始): {r2_original:.3f}")
print(f"    RMSE: {rmse_original:.2f}")
print(f"    平均不确定性(std): {mean_std:.2f}")
print(f"    最大不确定性: {max_std:.2f}")
print(f"    最小不确定性: {min_std:.2f}")

# 风险稳定性分类
companies['风险稳定性'] = '稳定'
companies.loc[companies['RSI预测标准差'] > mean_std * 1.5, '风险稳定性'] = '中等不稳定'
companies.loc[companies['RSI预测标准差'] > mean_std * 2, '风险稳定性'] = '高度不稳定'

stability_counts = companies['风险稳定性'].value_counts()
print(f"\n    风险稳定性分布:")
for cat, count in stability_counts.items():
    print(f"      {cat}: {count}家")

# ==================== 4. 保存结果 ====================
print("\n[4/4] 保存结果...")

output_dir = r"C:\Users\ASUS\Desktop\快刊_宜丰实验\outputs"
output_file = f"{output_dir}/Bootstrap不确定性分析_20260710.xlsx"

# 准备输出表格
output_cols = ['企业名称', '环境风险等级', 'RSI', 'RSI预测均值', 'RSI预测标准差', '95%CI下限', '95%CI上限', '不确定性95%', '风险稳定性']
output_df = companies[output_cols].sort_values('RSI预测标准差', ascending=False)

with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
    output_df.to_excel(writer, sheet_name='不确定性分析', index=False)

    # 汇总统计
    summary = pd.DataFrame({
        '指标': ['Bootstrap次数', 'R²', 'RMSE', '平均不确定性', '最大不确定性', '最小不确定性'],
        '值': [n_bootstrap, f"{r2_original:.3f}", f"{rmse_original:.2f}", f"{mean_std:.2f}", f"{max_std:.2f}", f"{min_std:.2f}"]
    })
    summary.to_excel(writer, sheet_name='汇总统计', index=False)

    # 各企业Bootstrap预测值
    boot_df = pd.DataFrame(all_predictions.T, columns=[f'boot_{i}' for i in range(n_bootstrap)])
    boot_df['企业名称'] = companies['企业名称'].values
    boot_df = boot_df[['企业名称'] + [f'boot_{i}' for i in range(n_bootstrap)]]
    boot_df.to_excel(writer, sheet_name='Bootstrap预测值', index=False)

print(f"结果已保存: {output_file}")

# ==================== 结论 ====================
print("\n" + "=" * 60)
print("实验11完成：Bootstrap不确定性分析")
print("=" * 60)
print(f"""
主要发现:
1. R² = {r2_original:.3f}: 模型拟合度{'较好' if r2_original > 0.7 else '中等' if r2_original > 0.5 else '较差'}
2. 平均不确定性(std): {mean_std:.2f}
3. 高度不稳定企业: {len(companies[companies['风险稳定性']=='高度不稳定'])}家

结论:
- Bootstrap分析表明RSI预测在{n_bootstrap}次重采样下的稳定性
- 风险稳定性分类可用于识别需要优先关注的"高风险但不确定"的企业
- 95%置信区间宽度越大，预测不确定性越高
""")
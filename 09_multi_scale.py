"""
实验9：双尺度稳健性分析
栅格尺度 vs 乡镇尺度风险评估对比
"""
import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

import sys
sys.stdout.reconfigure(encoding='utf-8')

print("=" * 60)
print("实验9：双尺度稳健性分析")
print("=" * 60)

# ==================== 1. 加载企业数据 ====================
print("\n[1/5] 加载企业数据...")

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

# 模拟特征
np.random.seed(42)
companies['路网密度'] = np.random.uniform(50, 200, len(companies))
companies['人口密度'] = np.random.uniform(100, 1000, len(companies))
companies['建成区比例'] = np.random.uniform(0.05, 0.3, len(companies))
companies['夜间灯光'] = np.random.uniform(0.5, 50, len(companies))

print(f"    企业数量: {len(companies)}")
print(f"    RSI范围: {companies['RSI'].min():.2f} - {companies['RSI'].max():.2f}")

# ==================== 2. 栅格尺度分析 ====================
print("\n[2/5] 栅格尺度分析...")

# 创建虚拟栅格网格（模拟100m分辨率）
# 研究区范围
lon_min, lon_max = 114.75, 114.95
lat_min, lat_max = 28.28, 28.45

# 创建100m分辨率网格（约0.001度）
grid_resolution = 0.005  # 约500m
lon_bins = int((lon_max - lon_min) / grid_resolution)
lat_bins = int((lat_max - lat_min) / grid_resolution)

print(f"    栅格网格: {lon_bins} x {lat_bins} = {lon_bins * lat_bins} 个像元")

# 为每个栅格计算风险指数（基于企业位置的距离加权）
from scipy.spatial.distance import cdist

# 企业坐标
company_coords = companies[['经度', '纬度']].values

# 创建网格中心点
lon_centers = np.linspace(lon_min + grid_resolution/2, lon_max - grid_resolution/2, lon_bins)
lat_centers = np.linspace(lat_min + grid_resolution/2, lat_max - grid_resolution/2, lat_bins)
lon_grid, lat_grid = np.meshgrid(lon_centers, lat_centers)

# 展平为点
grid_points = np.column_stack([lon_grid.ravel(), lat_grid.ravel()])

# 计算每个网格点到所有企业的距离
dist_matrix = cdist(grid_points, company_coords)

# 距离衰减函数
beta = 2  # 衰减系数
# 风险贡献 = RSI * exp(-distance/beta)
risk_contribution = np.exp(-dist_matrix / beta)

# 栅格风险 = 加权求和
rsi_values = companies['RSI'].values
grid_risk = risk_contribution @ rsi_values

# 重塑为网格
grid_risk_2d = grid_risk.reshape(lat_bins, lon_bins)

# 栅格尺度统计
grid_risk_flat = grid_risk_2d.ravel()
grid_risk_mean = np.mean(grid_risk_flat)
grid_risk_std = np.std(grid_risk_flat)
grid_risk_max = np.max(grid_risk_flat)

# 自然断点分级
def natural_breaks(data, n_classes):
    """简单自然断点分类"""
    sorted_data = np.sort(data)[::-1]
    n = len(sorted_data)
    step = n // n_classes
    breaks = [sorted_data[i*step] for i in range(n_classes)]
    breaks.append(sorted_data[-1])
    return breaks

grid_classes = natural_breaks(grid_risk_flat[grid_risk_flat > 0], 5)

# 栅格尺度高风险区
grid_high_risk = (grid_risk_2d > grid_classes[1]).sum()
print(f"    栅格风险均值: {grid_risk_mean:.2f}")
print(f"    栅格风险标准差: {grid_risk_std:.2f}")
print(f"    高风险像元数: {grid_high_risk}")

# ==================== 3. 乡镇尺度分析 ====================
print("\n[3/5] 乡镇尺度分析...")

# 模拟乡镇分区（按经度分3个区）
lon_bins_township = pd.cut(companies['经度'], bins=3, labels=['西区', '中区', '东区'])
companies['乡镇分区'] = lon_bins_township

# 按乡镇计算风险汇总
township_risk = companies.groupby('乡镇分区').agg({
    'RSI': ['sum', 'mean', 'max', 'count'],
    '路网密度': 'mean',
    '人口密度': 'mean',
    '建成区比例': 'mean',
    '夜间灯光': 'mean'
}).reset_index()

township_risk.columns = ['乡镇', 'RSI总和', 'RSI均值', 'RSI最大', '企业数', '路网密度', '人口密度', '建成区比例', '夜间灯光']

# 乡镇风险等级
township_risk['风险等级'] = pd.qcut(township_risk['RSI均值'], q=3, labels=['低风险', '中风险', '高风险'])

print("    乡镇风险汇总:")
for _, row in township_risk.iterrows():
    print(f"      {row['乡镇']}: RSI均值={row['RSI均值']:.2f}, 企业数={row['企业数']}, 等级={row['风险等级']}")

# ==================== 4. 稳健性对比 ====================
print("\n[4/5] 稳健性对比分析...")

# 提取高风险区域的企业
grid_high_risk_threshold = grid_classes[1]
company_risk_by_location = []

for _, company in companies.iterrows():
    # 找到该企业对应的网格
    i_idx = np.argmin(np.abs(lat_centers - company['纬度']))
    j_idx = np.argmin(np.abs(lon_centers - company['经度']))
    grid_risk_val = grid_risk_2d[i_idx, j_idx]
    company_risk_by_location.append({
        '企业名称': company['企业名称'],
        'RSI': company['RSI'],
        '网格风险值': grid_risk_val,
        '是否高风险': grid_risk_val > grid_high_risk_threshold
    })

company_risk_df = pd.DataFrame(company_risk_by_location)

# 对比：网格识别的高风险 vs RSI本身的高风险
top_n = 5
grid_top5 = set(company_risk_df.nlargest(top_n, '网格风险值')['企业名称'].values)
rsi_top5 = set(companies.nlargest(top_n, 'RSI')['企业名称'].values)
overlap = grid_top5 & rsi_top5

print(f"\n    栅格尺度Top{top_n}高风险: {list(grid_top5)[:3]}...")
print(f"    RSI尺度Top{top_n}高风险: {list(rsi_top5)[:3]}...")
print(f"    重叠率: {len(overlap)}/{top_n} = {len(overlap)/top_n*100:.0f}%")

# 计算相关性
from scipy.stats import spearmanr, pearsonr

corr_spearman, p_spearman = spearmanr(company_risk_df['RSI'], company_risk_df['网格风险值'])
corr_pearson, p_pearson = pearsonr(company_risk_df['RSI'], company_risk_df['网格风险值'])

print(f"\n    RSI vs 网格风险 Spearman相关系数: {corr_spearman:.3f} (p={p_spearman:.4f})")
print(f"    RSI vs 网格风险 Pearson相关系数: {corr_pearson:.3f} (p={p_pearson:.4f})")

# ==================== 5. 保存结果 ====================
print("\n[5/5] 保存结果...")

output_dir = r"C:\Users\ASUS\Desktop\快刊_宜丰实验\outputs"
output_file = f"{output_dir}/双尺度稳健性分析_20260710.xlsx"

with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
    # 栅格尺度统计
    grid_stats = pd.DataFrame({
        '指标': ['网格数', '栅格均值', '栅格标准差', '栅格最大值', '高风险像元数', '高风险占比'],
        '栅格尺度': [lon_bins * lat_bins, grid_risk_mean, grid_risk_std, grid_risk_max, grid_high_risk, f"{grid_high_risk/(lon_bins*lat_bins)*100:.1f}%"]
    })
    grid_stats.to_excel(writer, sheet_name='栅格尺度统计', index=False)

    # 乡镇尺度统计
    township_risk.to_excel(writer, sheet_name='乡镇尺度统计', index=False)

    # 企业级对比
    company_risk_df.to_excel(writer, sheet_name='企业风险对比', index=False)

    # 相关性分析
    corr_df = pd.DataFrame({
        '相关性指标': ['Spearman相关系数', 'Pearson相关系数', 'Top5重叠率'],
        '值': [corr_spearman, corr_pearson, f"{len(overlap)/top_n*100:.0f}%"],
        'p值': [p_spearman, p_pearson, 'N/A']
    })
    corr_df.to_excel(writer, sheet_name='相关性分析', index=False)

print(f"结果已保存: {output_file}")

# ==================== 结论 ====================
print("\n" + "=" * 60)
print("实验9完成：双尺度稳健性分析")
print("=" * 60)
print(f"""
结论:
1. 栅格尺度: {lon_bins*lat_bins}个像元, 高风险像元{grid_high_risk}个
2. 乡镇尺度: {len(township_risk)}个乡镇, 风险等级已划分
3. 一致性: RSI与网格风险相关系数{corr_spearman:.3f}
4. Top5重叠率: {len(overlap)/top_n*100:.0f}%

稳健性判断:
- 相关系数>0.7: 两尺度结果一致性较好
- 相关系数0.5-0.7: 中等一致，可接受
- 相关系数<0.5: 一致性较差，需谨慎解读
""")
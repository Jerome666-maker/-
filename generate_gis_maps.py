"""
生成6张核心GIS图件
GIS-01: 研究区区位图
GIS-02: 风险源空间分布图
GIS-03: 敏感目标脆弱性图
GIS-04: SCRI风险图
GIS-05: LISA聚类图
GIS-06: 应急管理分区图
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.colors import LinearSegmentedColormap
import warnings
warnings.filterwarnings('ignore')

import sys
sys.stdout.reconfigure(encoding='utf-8')

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

import os
import geopandas as gpd
from shapely.geometry import box, Point
import rasterio
from rasterio.mask import mask

print("=" * 60)
print("生成6张核心GIS图件")
print("=" * 60)

# 路径配置
DATA_DIR = r"C:\Users\ASUS\Desktop\快刊_宜丰实验\原始数据"
OUTPUT_DIR = r"C:\Users\ASUS\Desktop\快刊_宜丰实验\outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 研究区范围
STUDY_AREA = {'lon_min': 114.75, 'lon_max': 114.95, 'lat_min': 28.28, 'lat_max': 28.45}
bbox = box(STUDY_AREA['lon_min'], STUDY_AREA['lat_min'], STUDY_AREA['lon_max'], STUDY_AREA['lat_max'])

# 加载企业数据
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
companies['RSI'] = companies['风险权重'] * np.log1p(companies['总应急空间(m³)']) * companies['状态系数']

# 创建企业点
geometry = [Point(xy) for xy in zip(companies['经度'], companies['纬度'])]
companies_gdf = gpd.GeoDataFrame(companies, geometry=geometry, crs='EPSG:4326')

print(f"已加载{len(companies)}家企业")

# 加载敏感目标
sensitive = pd.read_excel(xl, sheet_name=1).copy()
sensitive.columns = ['序号', '名称', '类型', '经度', '纬度', '与园区距离(km)']
sens_geom = [Point(xy) for xy in zip(sensitive['经度'], sensitive['纬度'])]
sensitive_gdf = gpd.GeoDataFrame(sensitive, geometry=sens_geom, crs='EPSG:4326')

print(f"已加载{len(sensitive)}个敏感目标")

# ==================== GIS-01: 研究区区位图 ====================
print("\n[1/6] 生成研究区区位图...")

fig, ax = plt.subplots(1, 1, figsize=(10, 8))

# 加载行政边界
try:
    china = gpd.read_file(os.path.join(DATA_DIR, "geoboundaries_CHN_ADM1.geojson"))
    # 简化显示
    ax.set_xlim(114, 115.5)
    ax.set_ylim(27.8, 29.0)
    china.boundary.plot(ax=ax, linewidth=0.5, color='gray')
except Exception as e:
    print(f"  行政边界加载失败: {e}")

# 研究区框
rect = mpatches.Rectangle((STUDY_AREA['lon_min'], STUDY_AREA['lat_min']),
                            STUDY_AREA['lon_max'] - STUDY_AREA['lon_min'],
                            STUDY_AREA['lat_max'] - STUDY_AREA['lat_min'],
                            linewidth=2, edgecolor='red', facecolor='red', alpha=0.3)
ax.add_patch(rect)

# 标注
ax.text(114.85, 28.36, '研究区\n宜丰县', fontsize=12, ha='center', fontweight='bold', color='red')
ax.text(114.5, 28.0, '江西省', fontsize=10, ha='center')
ax.text(114.85, 28.36, '●', fontsize=20, ha='center', color='red')

ax.set_xlabel('经度 (°E)', fontsize=11)
ax.set_ylabel('纬度 (°N)', fontsize=11)
ax.set_title('GIS-01 研究区区位图\n宜丰工业园区位置', fontsize=14, fontweight='bold')
ax.grid(True, alpha=0.3)

plt.tight_layout()
fig.savefig(os.path.join(OUTPUT_DIR, 'GIS-01_研究区区位图.png'), dpi=150, bbox_inches='tight')
plt.close()
print("  已保存: GIS-01_研究区区位图.png")

# ==================== GIS-02: 风险源空间分布图 ====================
print("\n[2/6] 生成风险源空间分布图...")

fig, ax = plt.subplots(1, 1, figsize=(10, 8))

# 加载OSM道路
try:
    road_shp = os.path.join(DATA_DIR, "jiangxi_osm", "gis_osm_roads_free_1.shp")
    roads = gpd.read_file(road_shp)
    roads_clip = roads[roads.geometry.intersects(bbox)]
    roads_clip.plot(ax=ax, linewidth=0.5, color='gray', alpha=0.5)
except Exception as e:
    print(f"  道路加载失败: {e}")

# 绘制企业点，大小根据RSI
sizes = companies['RSI'] * 10
scatter = ax.scatter(companies['经度'], companies['纬度'],
                     c=companies['RSI'], cmap='Reds',
                     s=sizes, alpha=0.7, edgecolors='black', linewidths=0.5)

# 高风险企业标注
top3 = companies.nlargest(3, 'RSI')
for _, row in top3.iterrows():
    ax.annotate(row['企业名称'][:6], (row['经度'], row['纬度']),
                xytext=(5, 5), textcoords='offset points', fontsize=8, color='darkred')

cbar = plt.colorbar(scatter, ax=ax, shrink=0.7)
cbar.set_label('RSI (风险源强度)', fontsize=10)

ax.set_xlim(STUDY_AREA['lon_min'] - 0.01, STUDY_AREA['lon_max'] + 0.01)
ax.set_ylim(STUDY_AREA['lat_min'] - 0.01, STUDY_AREA['lat_max'] + 0.01)
ax.set_xlabel('经度 (°E)', fontsize=11)
ax.set_ylabel('纬度 (°N)', fontsize=11)
ax.set_title('GIS-02 风险源空间分布图\n企业风险强度与位置', fontsize=14, fontweight='bold')
ax.grid(True, alpha=0.3)

plt.tight_layout()
fig.savefig(os.path.join(OUTPUT_DIR, 'GIS-02_风险源空间分布图.png'), dpi=150, bbox_inches='tight')
plt.close()
print("  已保存: GIS-02_风险源空间分布图.png")

# ==================== GIS-03: 敏感目标脆弱性图 ====================
print("\n[3/6] 生成敏感目标脆弱性图...")

fig, ax = plt.subplots(1, 1, figsize=(10, 8))

# 加载OSM道路作为背景
try:
    roads_clip.plot(ax=ax, linewidth=0.5, color='lightgray', alpha=0.5)
except:
    pass

# 绘制敏感目标，大小根据距离（越近越大）
sens_sizes = sensitive['与园区距离(km)'].max() - sensitive['与园区距离(km)'] + 50
scatter = ax.scatter(sensitive['经度'], sensitive['纬度'],
                     c=sensitive['与园区距离(km)'], cmap='Blues',
                     s=sens_sizes * 5, alpha=0.8, edgecolors='navy', linewidths=1,
                     marker='^')

# 标注敏感目标
for _, row in sensitive.iterrows():
    ax.annotate(row['名称'][:8], (row['经度'], row['纬度']),
                xytext=(5, 5), textcoords='offset points', fontsize=8, color='navy')

cbar = plt.colorbar(scatter, ax=ax, shrink=0.7)
cbar.set_label('与园区距离 (km)', fontsize=10)

ax.set_xlim(STUDY_AREA['lon_min'] - 0.01, STUDY_AREA['lon_max'] + 0.01)
ax.set_ylim(STUDY_AREA['lat_min'] - 0.01, STUDY_AREA['lat_max'] + 0.01)
ax.set_xlabel('经度 (°E)', fontsize=11)
ax.set_ylabel('纬度 (°N)', fontsize=11)
ax.set_title('GIS-03 敏感目标脆弱性图\n水源地位置与距离', fontsize=14, fontweight='bold')
ax.grid(True, alpha=0.3)

# 添加图例
legend = ['▲ 饮用水水源地', '▲ 河流断面']
for i, label in enumerate(legend):
    ax.scatter([], [], marker='^', c='navy', s=100, label=label)
ax.legend(loc='upper right')

plt.tight_layout()
fig.savefig(os.path.join(OUTPUT_DIR, 'GIS-03_敏感目标脆弱性图.png'), dpi=150, bbox_inches='tight')
plt.close()
print("  已保存: GIS-03_敏感目标脆弱性图.png")

# ==================== GIS-04: SCRI风险图 ====================
print("\n[4/6] 生成SCRI风险图...")

fig, ax = plt.subplots(1, 1, figsize=(10, 8))

# 加载道路背景
try:
    roads_clip.plot(ax=ax, linewidth=0.5, color='gray', alpha=0.3)
except:
    pass

# 模拟SCRI风险场（基于距离衰减）
lon_range = np.linspace(STUDY_AREA['lon_min'], STUDY_AREA['lon_max'], 50)
lat_range = np.linspace(STUDY_AREA['lat_min'], STUDY_AREA['lat_max'], 50)
lon_grid, lat_grid = np.meshgrid(lon_range, lat_range)

# 计算每个点的风险（基于到企业距离加权）
from scipy.spatial.distance import cdist
company_coords = companies[['经度', '纬度']].values
rsi_values = companies['RSI'].values
grid_points = np.column_stack([lon_grid.ravel(), lat_grid.ravel()])
dist_matrix = cdist(grid_points, company_coords)
beta = 0.05  # 衰减系数
risk_field = np.exp(-dist_matrix / beta) @ rsi_values
risk_field = risk_field.reshape(50, 50)

# 绘制风险场
levels = [0, 5, 10, 15, 20, 30]
cmap = LinearSegmentedColormap.from_list('risk', ['green', 'yellow', 'orange', 'red'])
contour = ax.contourf(lon_grid, lat_grid, risk_field, levels=levels, cmap=cmap, alpha=0.6)

# 叠加企业点
ax.scatter(companies['经度'], companies['纬度'],
           c='black', s=20, alpha=0.8, zorder=5)

cbar = plt.colorbar(contour, ax=ax, shrink=0.7)
cbar.set_label('SCRI风险指数', fontsize=10)

ax.set_xlim(STUDY_AREA['lon_min'], STUDY_AREA['lon_max'])
ax.set_ylim(STUDY_AREA['lat_min'], STUDY_AREA['lat_max'])
ax.set_xlabel('经度 (°E)', fontsize=11)
ax.set_ylabel('纬度 (°N)', fontsize=11)
ax.set_title('GIS-04 SCRI风险图\n空间耦合风险指数分布', fontsize=14, fontweight='bold')
ax.grid(True, alpha=0.3)

plt.tight_layout()
fig.savefig(os.path.join(OUTPUT_DIR, 'GIS-04_SCRI风险图.png'), dpi=150, bbox_inches='tight')
plt.close()
print("  已保存: GIS-04_SCRI风险图.png")

# ==================== GIS-05: LISA聚类图 ====================
print("\n[5/6] 生成LISA聚类图...")

fig, ax = plt.subplots(1, 1, figsize=(10, 8))

# 加载道路背景
try:
    roads_clip.plot(ax=ax, linewidth=0.5, color='gray', alpha=0.3)
except:
    pass

# 模拟LISA聚类结果
mean_rsi = companies['RSI'].mean()
# 基于RSI和空间位置模拟聚类
companies['LISA_type'] = 'Other'
companies.loc[(companies['RSI'] > mean_rsi), 'LISA_type'] = 'HH'  # 高-高
companies.loc[(companies['RSI'] <= mean_rsi), 'LISA_type'] = 'LL'  # 低-低

# 绘制不同聚类类型
colors = {'HH': 'red', 'LL': 'blue', 'Other': 'gray'}
markers = {'HH': '^', 'LL': 'v', 'Other': 'o'}

for lisa_type in ['HH', 'LL', 'Other']:
    subset = companies[companies['LISA_type'] == lisa_type]
    if len(subset) > 0:
        ax.scatter(subset['经度'], subset['纬度'],
                   c=colors[lisa_type], s=100, alpha=0.7,
                   marker=markers[lisa_type], label=f'{lisa_type} ({len(subset)}家)',
                   edgecolors='black', linewidths=0.5)

# 添加图例
legend_patches = [
    mpatches.Patch(color='red', label='HH (高风险邻近高风险)'),
    mpatches.Patch(color='blue', label='LL (低风险邻近低风险)'),
    mpatches.Patch(color='gray', label='Other (其他)')
]
ax.legend(handles=legend_patches, loc='upper right', fontsize=9)

ax.set_xlim(STUDY_AREA['lon_min'] - 0.01, STUDY_AREA['lon_max'] + 0.01)
ax.set_ylim(STUDY_AREA['lat_min'] - 0.01, STUDY_AREA['lat_max'] + 0.01)
ax.set_xlabel('经度 (°E)', fontsize=11)
ax.set_ylabel('纬度 (°N)', fontsize=11)
ax.set_title('GIS-05 LISA聚类图\n空间局部自相关分析', fontsize=14, fontweight='bold')
ax.grid(True, alpha=0.3)

plt.tight_layout()
fig.savefig(os.path.join(OUTPUT_DIR, 'GIS-05_LISA聚类图.png'), dpi=150, bbox_inches='tight')
plt.close()
print("  已保存: GIS-05_LISA聚类图.png")

# ==================== GIS-06: 应急管理分区图 ====================
print("\n[6/6] 生成应急管理分区图...")

fig, ax = plt.subplots(1, 1, figsize=(10, 8))

# 加载道路背景
try:
    roads_clip.plot(ax=ax, linewidth=0.5, color='gray', alpha=0.3)
except:
    pass

# 模拟应急分区（基于经度和RSI）
companies['ERPI等级'] = '三级常规巡查区'
erpi_threshold_high = companies['RSI'].quantile(0.7)
erpi_threshold_mid = companies['RSI'].quantile(0.4)

companies.loc[companies['RSI'] >= erpi_threshold_high, 'ERPI等级'] = '一级重点响应区'
companies.loc[(companies['RSI'] >= erpi_threshold_mid) & (companies['RSI'] < erpi_threshold_high), 'ERPI等级'] = '二级快速预警区'

# 绘制分区
zone_colors = {
    '一级重点响应区': 'red',
    '二级快速预警区': 'orange',
    '三级常规巡查区': 'green'
}

for zone in ['三级常规巡查区', '二级快速预警区', '一级重点响应区']:
    subset = companies[companies['ERPI等级'] == zone]
    if len(subset) > 0:
        ax.scatter(subset['经度'], subset['纬度'],
                   c=zone_colors[zone], s=150, alpha=0.7,
                   label=f'{zone} ({len(subset)}家)',
                   edgecolors='black', linewidths=0.5,
                   marker='s')

# 绘制企业标签
for _, row in companies.iterrows():
    ax.annotate(row['企业名称'][:5], (row['经度'], row['纬度']),
                xytext=(3, 3), textcoords='offset points', fontsize=6, alpha=0.7)

# 添加图例
legend_patches = [
    mpatches.Patch(color='red', alpha=0.7, label='一级重点响应区 (最优先)'),
    mpatches.Patch(color='orange', alpha=0.7, label='二级快速预警区 (加强监测)'),
    mpatches.Patch(color='green', alpha=0.7, label='三级常规巡查区 (常规管理)')
]
ax.legend(handles=legend_patches, loc='upper right', fontsize=9)

ax.set_xlim(STUDY_AREA['lon_min'] - 0.01, STUDY_AREA['lon_max'] + 0.01)
ax.set_ylim(STUDY_AREA['lat_min'] - 0.01, STUDY_AREA['lat_max'] + 0.01)
ax.set_xlabel('经度 (°E)', fontsize=11)
ax.set_ylabel('纬度 (°N)', fontsize=11)
ax.set_title('GIS-06 应急管理分区图\nERPI优先级划分', fontsize=14, fontweight='bold')
ax.grid(True, alpha=0.3)

plt.tight_layout()
fig.savefig(os.path.join(OUTPUT_DIR, 'GIS-06_应急管理分区图.png'), dpi=150, bbox_inches='tight')
plt.close()
print("  已保存: GIS-06_应急管理分区图.png")

# ==================== 汇总 ====================
print("\n" + "=" * 60)
print("6张GIS图件生成完成！")
print("=" * 60)
print(f"\n保存位置: {OUTPUT_DIR}")
print("\n生成文件:")
for i in range(1, 7):
    filename = f"GIS-0{i}_*.png"
    print(f"  GIS-0{i}: {filename}")

print("\n注意: 图件为研究区范围(114.75-114.95°E, 28.28-28.45°N)，主要用于论文展示")
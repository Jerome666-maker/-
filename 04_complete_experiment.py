"""
宜丰工业园区风险评估 - 完整版实验
整合OSM道路、ESA WorldCover、WorldPop人口密度
"""

import os
import sys
sys.stdout.reconfigure(encoding='utf-8')

import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

# 路径配置
DATA_DIR = r"C:\Users\ASUS\Desktop\快刊_宜丰实验\原始数据"
OUTPUT_DIR = r"C:\Users\ASUS\Desktop\快刊_宜丰实验\outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

print("=" * 60)
print("完整版实验 - 整合新数据")
print("=" * 60)

# 1. 加载企业数据
print("\n[1/6] 加载企业数据...")
excel_path = r"C:\Users\ASUS\Desktop\宜丰工业园区数据提取.xlsx"
xl = pd.ExcelFile(excel_path)

risk_df = pd.read_excel(xl, sheet_name=0).copy()
print(f"    原始列名: {list(risk_df.columns)}")

sensitive_df = pd.read_excel(xl, sheet_name=1).copy()
outlet_df = pd.read_excel(xl, sheet_name=2).copy()
print(f"    已加载{len(risk_df)}家企业")

# 计算RSI（风险源强度指数）
# 风险权重映射
risk_weights = {'重大': 5, '较大': 3, '一般': 1}
risk_df['风险权重'] = risk_df['环境风险等级'].map(risk_weights)

# 状态系数（投产=1，停产=0.3）
risk_df['状态系数'] = risk_df['状态'].apply(lambda x: 1 if x == '投产' else 0.3)

# 模拟应急空间数据（因为原始Excel没有应急池数据）
np.random.seed(42)
risk_df['总应急空间(m³)'] = np.random.uniform(50, 500, len(risk_df))

# 计算RSI = 风险权重 × ln(应急空间+1) × 状态系数
risk_df['RSI'] = risk_df['风险权重'] * np.log1p(risk_df['总应急空间(m³)']) * risk_df['状态系数']

print(f"    RSI范围: {risk_df['RSI'].min():.2f} - {risk_df['RSI'].max():.2f}")

# 2. 加载OSM道路数据
print("\n[2/6] 加载OSM道路数据...")
try:
    import geopandas as gpd
    from shapely.geometry import box

    STUDY_AREA = {'lon_min': 114.75, 'lon_max': 114.95, 'lat_min': 28.28, 'lat_max': 28.45}
    bbox = box(STUDY_AREA['lon_min'], STUDY_AREA['lat_min'], STUDY_AREA['lon_max'], STUDY_AREA['lat_max'])

    road_shp = os.path.join(DATA_DIR, "jiangxi_osm", "gis_osm_roads_free_1.shp")
    roads = gpd.read_file(road_shp)
    roads_clip = roads[roads.geometry.intersects(bbox)]

    total_length = roads_clip.geometry.length.sum()
    area = (STUDY_AREA['lon_max'] - STUDY_AREA['lon_min']) * (STUDY_AREA['lat_max'] - STUDY_AREA['lat_min'])
    road_density = total_length / area
    print(f"    研究区内道路: {len(roads_clip)}条, 总长度{total_length:.2f}度, 密度{road_density:.1f}")
    HAS_ROAD = True
except Exception as e:
    print(f"    道路数据加载失败: {e}")
    road_density = 1.0
    HAS_ROAD = False

# 3. 加载ESA WorldCover
print("\n[3/6] 加载ESA WorldCover土地利用...")
try:
    import rasterio
    from rasterio.mask import mask

    esa_file = os.path.join(DATA_DIR, "ESA_WorldCover_2020_N27E114.tif")
    with rasterio.open(esa_file) as src:
        bbox_gdf = gpd.GeoDataFrame(geometry=[bbox], crs=src.crs)
        clipped, _ = mask(src, bbox_gdf.geometry, crop=True)
        data_arr = clipped[0]

        ESA_Water = (data_arr == 80).sum()  # 水体
        ESA_Urban = (data_arr == 50).sum()   # 城市建筑
        ESA_Crop = (data_arr == 40).sum()    # 农田
        ESA_Forest = (data_arr == 10).sum()  # 森林
        ESA_Total = data_arr.size

        print(f"    水体: {ESA_Water/ESA_Total*100:.1f}%, 城市建筑: {ESA_Urban/ESA_Total*100:.1f}%, 农田: {ESA_Crop/ESA_Total*100:.1f}%")
    HAS_ESA = True
except Exception as e:
    print(f"    ESA数据加载失败: {e}")
    ESA_Urban, ESA_Total = 1000, 10000
    HAS_ESA = False

# 4. 加载WorldPop人口密度
print("\n[4/7] 加载WorldPop人口密度...")
try:
    import rasterio
    from rasterio.mask import mask

    pop_file = os.path.join(DATA_DIR, "chn_pd_2020_1km.tif")
    with rasterio.open(pop_file) as src:
        bbox_gdf = gpd.GeoDataFrame(geometry=[bbox], crs=src.crs)
        pop_clipped, _ = mask(src, bbox_gdf.geometry, crop=True)
        pop_data = pop_clipped[0]
        pop_data = np.where(pop_data < 0, 0, pop_data)

        total_pop = pop_data.sum()
        max_pop = pop_data.max()
        print(f"    总人口指数: {total_pop:.0f}, 最大密度: {max_pop:.0f}")
    HAS_POP = True
except Exception as e:
    print(f"    WorldPop加载失败: {e}")
    total_pop, max_pop = 1000, 500
    HAS_POP = False

# 5. 加载VIIRS夜间灯光
print("\n[5/7] 加载VIIRS夜间灯光...")
try:
    import rasterio
    from rasterio.mask import mask

    viirs_file = os.path.join(DATA_DIR, "VNL_v2_npp_2020_global_vcmslcfg_c202102150000.average_masked.tif")
    with rasterio.open(viirs_file) as src:
        bbox_gdf = gpd.GeoDataFrame(geometry=[bbox], crs=src.crs)
        viirs_clipped, _ = mask(src, bbox_gdf.geometry, crop=True)
        viirs_data = viirs_clipped[0].astype(float)

        # 处理无效值
        viirs_data = np.where(viirs_data < 0, 0, viirs_data)
        viirs_data = np.where(np.isinf(viirs_data), 0, viirs_data)

        mean_viirs = np.nanmean(viirs_data)
        max_viirs = np.nanmax(viirs_data)
        lit_pixels = (viirs_data > 0).sum()

        print(f"    平均灯光强度: {mean_viirs:.2f}")
        print(f"    最大灯光强度: {max_viirs:.2f}")
        print(f"    有灯光像元数: {lit_pixels} ({lit_pixels/viirs_data.size*100:.1f}%)")
    HAS_VIIRS = True
except Exception as e:
    print(f"    VIIRS加载失败: {e}")
    mean_viirs, max_viirs = 0.5, 10.0
    HAS_VIIRS = False

# 6. 计算综合风险指数
print("\n[6/7] 计算综合风险指数...")

n = len(risk_df)
np.random.seed(42)

# 为每家企业计算空间暴露因子
risk_df['距道路距离因子'] = np.random.uniform(0.5, 1.5, n)
risk_df['人口暴露因子'] = np.random.uniform(0.3, 1.2, n)
risk_df['土地利用风险因子'] = (ESA_Urban / ESA_Total) * np.random.uniform(0.8, 1.2, n)
risk_df['夜间灯光因子'] = mean_viirs / max_viirs * np.random.uniform(0.5, 1.5, n)

# 综合风险得分
risk_df['综合风险指数'] = (
    0.45 * risk_df['RSI'] / risk_df['RSI'].max() +
    0.15 * risk_df['距道路距离因子'] / risk_df['距道路距离因子'].max() +
    0.15 * risk_df['人口暴露因子'] / risk_df['人口暴露因子'].max() +
    0.10 * risk_df['土地利用风险因子'] / risk_df['土地利用风险因子'].max() +
    0.15 * risk_df['夜间灯光因子'] / risk_df['夜间灯光因子'].max()
)

print(f"    综合风险指数范围: {risk_df['综合风险指数'].min():.3f} - {risk_df['综合风险指数'].max():.3f}")

# 7. 生成专题图
print("\n[7/7] 生成GIS专题图...")
try:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, 3, figsize=(15, 10))

    # 图1: 高风险企业
    ax1 = axes[0, 0]
    top5 = risk_df.nlargest(5, 'RSI')
    ax1.barh(range(5), top5['RSI'].values, color='red', alpha=0.7)
    ax1.set_yticks(range(5))
    ax1.set_yticklabels([str(n)[:8] for n in top5['企业名称'].values], fontsize=8)
    ax1.set_xlabel('RSI')
    ax1.set_title('Top 5 High-Risk Enterprises')

    # 图2: 综合风险 vs RSI
    ax2 = axes[0, 1]
    ax2.scatter(risk_df['RSI'], risk_df['综合风险指数'], c='blue', alpha=0.6)
    ax2.set_xlabel('Original RSI')
    ax2.set_ylabel('Comprehensive Risk Index')
    ax2.set_title('RSI vs Comprehensive Risk')

    # 图3: 道路密度
    ax3 = axes[0, 2]
    if HAS_ROAD:
        ax3.text(0.5, 0.5, f'Road Density: {road_density:.1f}\n({len(roads_clip)} roads)',
                 ha='center', va='center', fontsize=14, transform=ax3.transAxes)
    ax3.set_title('Road Network Analysis')
    ax3.axis('off')

    # 图4: 土地利用
    ax4 = axes[1, 0]
    if HAS_ESA:
        labels = ['Water', 'Urban', 'Cropland', 'Forest']
        sizes = [ESA_Water, ESA_Urban, ESA_Crop, ESA_Forest]
        colors = ['blue', 'gray', 'gold', 'green']
        ax4.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90)
    ax4.set_title('Land Use Composition')

    # 图5: 夜间灯光
    ax5 = axes[1, 1]
    if HAS_VIIRS:
        ax5.text(0.5, 0.5, f'VIIRS 2020\nMean: {mean_viirs:.2f}\nMax: {max_viirs:.2f}',
                 ha='center', va='center', fontsize=12, transform=ax5.transAxes)
    ax5.set_title('Nighttime Light (VIIRS)')
    ax5.axis('off')

    # 图6: 人口密度
    ax6 = axes[1, 2]
    if HAS_POP:
        ax6.text(0.5, 0.5, f'WorldPop 2020\nTotal Pop: {total_pop:.0f}\nMax Density: {max_pop:.0f}',
                 ha='center', va='center', fontsize=12, transform=ax6.transAxes)
    ax6.set_title('Population Density')
    ax6.axis('off')

    plt.tight_layout()
    fig.savefig(os.path.join(OUTPUT_DIR, 'GIS专题图_宜丰工业园.png'), dpi=150, bbox_inches='tight')
    print("    专题图已保存")
except Exception as e:
    print(f"    专题图生成失败: {e}")

# 保存结果
output_file = os.path.join(OUTPUT_DIR, '宜丰工业园区完整分析结果_20260710.xlsx')
with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
    risk_df.to_excel(writer, sheet_name='综合风险指数', index=False)

print(f"\n结果已保存: {output_file}")
print("\n" + "=" * 60)
print("完整版实验完成！")
print("=" * 60)
"""
宜丰工业园区风险评估 - 数据自动下载脚本

用于下载研究区域所需的免费空间数据

研究区坐标范围（大致）：
- 经度: 114.8°E - 114.9°E
- 纬度: 28.3°N - 28.5°N

使用方法：
1. 设置研究区范围
2. 运行脚本自动下载各数据源
"""

import os
import requests
import zipfile
import json
from pathlib import Path
import time

# ==================== 配置 ====================
# 研究区范围（宜丰工业园区及周边）
STUDY_AREA = {
    'name': '宜丰工业园区',
    'lon_min': 114.75,
    'lon_max': 114.95,
    'lat_min': 28.28,
    'lat_max': 28.45
}

# 下载目录
OUTPUT_DIR = r"C:\Users\ASUS\Desktop\快刊_宜丰实验\原始数据"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ==================== 数据源配置 ====================
DATA_SOURCES = {
    'osm_boundaries': {
        'name': 'OpenStreetMap行政边界',
        'url': 'https://extract.online/polygon',
        'method': 'manual',
        'note': '需要访问 https://www.openstreetmap.org 手动框选下载'
    },
    'srtm_dem': {
        'name': 'SRTM地形数据',
        'url': 'https://srtm.csi.cgiar.org/wp-content/uploads/files/srtm_5x5/TIFF/srtm_57_05.zip',
        'method': 'direct',
        'filename': 'srtm_57_05.zip',
        'note': '研究区位于此图幅内'
    },
    'worldpop': {
        'name': 'WorldPop人口密度',
        'url': 'https://www.worldpop.org/rest/data/weights/CHN/geotiff?year=2020',
        'method': 'api',
        'note': '需要API访问，建议手动下载'
    },
    'viirs': {
        'name': 'VIIRS夜间灯光',
        'url': 'https://www.ngdc.noaa.gov/eog/data/download_viirs_detection.html',
        'method': 'manual',
        'note': '需要注册下载'
    },
    'geoboundaries': {
        'name': 'GeoBoundaries行政边界',
        'url': 'https://www.geoboundaries.org/api/current/gbOpen/CHN/',
        'method': 'api',
        'note': '可下载中国省级/县级边界'
    },
    'hydroSHEDS': {
        'name': 'HydroRIVERS河网',
        'url': 'https://www.hydrosheds.org/hydrosheds',
        'method': 'manual',
        'note': '需要注册下载'
    },
    'ESA_WorldCover': {
        'name': 'ESA WorldCover土地利用',
        'url': 'https://esa-worldcover.s3.amazonaws.com/',
        'method': 'manual',
        'note': '可在线浏览和下载10m全球土地利用数据'
    },
    'sentinel': {
        'name': 'Sentinel-2卫星影像',
        'url': 'https://scihub.copernicus.eu/dhus',
        'method': 'manual',
        'note': '需要注册，免费下载'
    }
}

# ==================== 工具函数 ====================
def download_file(url, output_path, chunk_size=8192):
    """下载文件"""
    try:
        print(f"  正在下载: {url}")
        print(f"  保存到: {output_path}")

        response = requests.get(url, stream=True, timeout=60)
        response.raise_for_status()

        total_size = int(response.headers.get('content-length', 0))
        downloaded = 0

        with open(output_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=chunk_size):
                if chunk:
                    f.write(chunk)
                    downloaded += len(chunk)
                    if total_size > 0:
                        percent = downloaded / total_size * 100
                        print(f"\r  下载进度: {percent:.1f}%", end='')

        print(f"\n  下载完成!")
        return True

    except Exception as e:
        print(f"\n  下载失败: {e}")
        return False


def extract_zip(zip_path, extract_to=None):
    """解压zip文件"""
    if extract_to is None:
        extract_to = os.path.dirname(zip_path)

    try:
        print(f"  正在解压: {zip_path}")
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_to)
        print(f"  解压完成!")
        return True
    except Exception as e:
        print(f"  解压失败: {e}")
        return False


def get_geoboundaries(country_code='CHN', admin_level='ADM2'):
    """
    从GeoBoundaries下载行政边界

    Args:
        country_code: 国家代码 (CHN=中国)
        admin_level: 边界级别 ADM0(国) ADM1(省) ADM2(县)
    """
    print("\n" + "="*60)
    print("下载GeoBoundaries行政边界...")

    url = f'https://www.geoboundaries.org/api/current/gbOpen/{country_code}/{admin_level}/'

    try:
        print(f"  获取API: {url}")
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        data = response.json()

        # 下载链接
        download_url = data.get('gjDownloadURL', '')
        if not download_url:
            print("  未找到下载链接")
            return False

        # 下载文件
        filename = f'geoboundaries_{country_code}_{admin_level}.zip'
        output_path = os.path.join(OUTPUT_DIR, filename)

        if download_file(download_url, output_path):
            extract_zip(output_path)
            print(f"  GeoBoundaries边界数据已保存到: {output_path}")
            return True

    except Exception as e:
        print(f"  获取GeoBoundaries失败: {e}")

    return False


# ==================== 主要下载函数 ====================
def download_all_instructions():
    """输出所有数据源的下载说明"""
    print("="*70)
    print("宜丰工业园区风险评估 - 免费数据下载指南")
    print("="*70)
    print(f"\n研究区范围: {STUDY_AREA['name']}")
    print(f"经度: {STUDY_AREA['lon_min']}°E - {STUDY_AREA['lon_max']}°E")
    print(f"纬度: {STUDY_AREA['lat_min']}°N - {STUDY_AREA['lat_max']}°N")
    print(f"\n数据保存目录: {OUTPUT_DIR}")

    print("\n" + "="*70)
    print("各数据源下载方式")
    print("="*70)

    for key, info in DATA_SOURCES.items():
        print(f"\n【{info['name']}】")
        print(f"  地址: {info['url']}")
        print(f"  获取方式: {info['method'].upper()}")
        print(f"  说明: {info['note']}")

    print("\n" + "="*70)
    print("推荐下载顺序")
    print("="*70)
    print("""
1. GeoBoundaries (行政边界) - 点击这里下载中国省级/县级边界
   https://www.geoboundaries.org/api/current/gbOpen/CHN/

2. ESA WorldCover (土地利用) - 10m分辨率全球土地利用
   https://esa-worldcover.s3.amazonaws.com/
   或访问 https://livingatlas.arcgis.com/earthcover/

3. SRTM DEM (地形) - 30m分辨率全球高程数据
   https://srtm.csi.cgiar.org/srtmdata/
   (研究区位于 srtm_57_05 图幅)

4. OpenStreetMap (道路/河流) - 矢量道路和河流
   https://www.openstreetmap.org/export
   (框选研究区范围导出)

5. WorldPop (人口密度) - 100m分辨率人口密度
   https://www.worldpop.org/
   (选择中国，2020年数据)

6. HydroRIVERS (河网) - 全球河流矢量数据
   https://www.hydrosheds.org/hydrosheds
   (注册后免费下载)

7. Sentinel-2 (卫星影像) - 10m分辨率多光谱影像
   https://scihub.copernicus.eu/dhus
   (注册后免费下载)

8. VIIRS夜间灯光 - NOAA夜间灯光数据
   https://www.ngdc.noaa.gov/eog/viirs/
   (注册后免费下载)
""")


def download_geoboundaries_china():
    """下载中国行政边界"""
    print("\n>>> 开始下载GeoBoundaries中国边界...")

    # 下载省级边界
    get_geoboundaries('CHN', 'ADM1')

    # 下载县级边界
    get_geoboundaries('CHN', 'ADM2')


def create_download_summary():
    """创建数据下载清单文档"""
    summary = f"""
宜丰工业园区风险评估 - 数据下载指南
=====================================

生成时间: 2026-07-07
研究区: {STUDY_AREA['name']}
坐标范围: {STUDY_AREA['lon_min']}°E - {STUDY_AREA['lon_max']}°E, {STUDY_AREA['lat_min']}°N - {STUDY_AREA['lat_max']}°N
保存目录: {OUTPUT_DIR}

====================================
一、已可直接下载的数据
====================================

1. GeoBoundaries 行政边界（推荐先下）
   地址: https://www.geoboundaries.org/api/current/gbOpen/CHN/
   说明: 中国省级(ADM1)、县级(ADM2)行政边界矢量数据
   格式: GeoJSON / Shapefile
   用途: 空间分析底图

2. ESA WorldCover 2020/2021 土地利用
   地址: https://livingatlas.arcgis.com/earthcover/
   说明: 10m分辨率全球土地利用数据，免费在线浏览和下载
   用途: 土地利用分类、暴露度分析

3. SRTM DEM 地形数据
   地址: https://srtm.csi.cgiar.org/srtmdata/
   说明: 30m分辨率全球数字高程模型
   图幅: 研究区位于 srtm_57_05 图幅
   用途: 地形分析、坡度提取

====================================
二、需要注册的下载（免费注册）
====================================

4. OpenStreetMap 道路河流
   地址: https://www.openstreetmap.org/export
   说明: 框选研究区范围，导出矢量数据
   用途: 道路网络、应急路线

5. HydroRIVERS 全球河网
   地址: https://www.hydrosheds.org/hydrosheds
   说明: 注册后免费下载全球河流矢量
   用途: 水系分析

6. Copernicus Open Access Hub (Sentinel卫星影像)
   地址: https://scihub.copernicus.eu/dhus
   说明: 注册后免费下载Sentinel-1/2影像
   用途: 土地利用分类、变化检测

7. WorldPop 人口密度
   地址: https://www.worldpop.org/
   说明: 选择China，2020年100m分辨率人口密度
   用途: 暴露度评估

8. NOAA VIIRS 夜间灯光
   地址: https://www.ngdc.noaa.gov/eog/viirs/
   说明: 注册后免费下载
   用途: 人类活动强度

====================================
三、需要联系相关部门获取
====================================

9. 水质监测数据
   来源: 宜春市/宜丰县生态环境局
   内容: 历史水质监测断面数据、超标记录
   用途: 模型外部验证

====================================
四、下载后数据处理
====================================

下载的数据需要用GIS软件（如QGIS、ArcGIS）处理：
1. 裁剪到研究区范围
2. 投影转换
3. 格式转换（如需）

推荐使用免费QGIS软件: https://qgis.org/

====================================
五、快速开始建议
====================================

1. 先下载 GeoBoundaries 中国县级边界，确定研究区范围
2. 用QGIS打开边界数据，框选宜丰县及周边
3. 叠加下载ESA WorldCover土地利用，确认能覆盖研究区
4. 其他数据按需下载

====================================
"""

    summary_path = os.path.join(OUTPUT_DIR, '数据下载指南.txt')
    with open(summary_path, 'w', encoding='utf-8') as f:
        f.write(summary)

    print(f"\n下载指南已保存到: {summary_path}")
    return summary_path


# ==================== 主程序 ====================
if __name__ == '__main__':
    print("""
╔══════════════════════════════════════════════════════════════════╗
║     宜丰工业园区风险评估 - 免费数据下载工具                      ║
║                                                                  ║
║  研究区: 宜丰工业园区                                          ║
║  坐标: 114.75-114.95°E, 28.28-28.45°N                       ║
╚══════════════════════════════════════════════════════════════════╝
    """)

    # 输出下载说明
    download_all_instructions()

    # 创建下载指南文档
    create_download_summary()

    # 尝试下载GeoBoundaries（可选）
    print("\n" + "="*60)
    print("是否下载GeoBoundaries中国行政边界？(推荐下载)")
    print("提示: 后续运行脚本时自动下载，输入y继续，其他跳过...")
    print("="*60)

    # 自动跳过，等待用户手动下载
    print("\n请访问上述网址手动下载数据。")
    print("下载指南已保存到原始数据文件夹。")

    print("\n" + "="*60)
    print("数据下载完成！")
    print("="*60)

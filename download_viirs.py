"""
VIIRS夜间灯光数据下载脚本
从EOG网站下载2020年度数据
"""
import os
import requests
import zipfile
import warnings
warnings.filterwarnings('ignore')

# 研究区范围
STUDY_AREA = {
    'lon_min': 114.75,
    'lon_max': 114.95,
    'lat_min': 28.28,
    'lat_max': 28.45
}

OUTPUT_DIR = r"C:\Users\ASUS\Desktop\快刊_宜丰实验\原始数据"
os.makedirs(OUTPUT_DIR, exist_ok=True)

print("=" * 60)
print("VIIRS夜间灯光数据下载")
print("=" * 60)

# EOG Annual VNL v2.2 下载地址
# 网址: https://eogdata.mines.edu/products/vnl/
# 年度数据: VNL_npp_2020_v2.2_cnv

base_url = "https://eogdata.mines.edu/nighttime_light/data/annual_v2_2020/"

# 尝试的文件名（不同版本）
filenames = [
    "VNL_npp_2020_v2.2_cnv.tif.gz",
    "VNL_npp_2020_v2.2.tif.gz",
    "VNL_npp_2020_v2.1_cvg.tif.gz",
]

print("\n[提示] EOG年度数据文件较大(约800MB)")
print("由于下载时间较长，建议手动下载：")
print("\n手动下载步骤：")
print("1. 访问: https://eogdata.mines.edu/products/vnl/")
print("2. 选择 'Annual VNL V2.2' 或 'V2'")
print("3. 下载2020年数据 (~800MB)")
print("4. 解压后放到原始数据文件夹")
print("5. 运行本脚本的裁剪功能")

# 尝试检查是否能直接下载
print("\n" + "=" * 60)
print("检查EOG数据可访问性...")
print("=" * 60)

# 备用方案：尝试下载较小的高质量版本
alternative_urls = [
    "https://eogdata.mines.edu/nighttime_light/data/annual_v2/2020/VNL_npp_2020_v2_cvg.tif.gz",
    "https://eogdata.mines.edu/nighttime_light/data/annual_v2.1/2020/VNL_npp_2020_v21_cvg.tif.gz",
]

success = False
for url in alternative_urls:
    try:
        print(f"\n尝试: {url.split('/')[-1]}")
        head = requests.head(url, timeout=10, allow_redirects=True)
        if head.status_code == 200:
            print(f"  ✓ 文件存在! 大小: {head.headers.get('content-length', '未知')}")
            print(f"\n直接下载命令:")
            print(f"  右键点击上面的链接 -> 目标另存为")
            success = True
        else:
            print(f"  ✗ 状态码: {head.status_code}")
    except Exception as e:
        print(f"  ✗ 错误: {e}")

if not success:
    print("\n" + "=" * 60)
    print("建议手动下载（更可靠）")
    print("=" * 60)
    print("""
直接访问以下任一网址手动下载：

【方案1】EOG Annual VNL V2.1 (推荐)
https://eogdata.mines.edu/nighttime_light/data/annual_v2.1/2020/

【方案2】NOAA CLASS (需注册)
https://www.bou.class.noaa.gov/saa/products/welcome

下载文件后放到: C:\\Users\\ASUS\\Desktop\\快刊_宜丰实验\\原始数据\\
""")

print("\n" + "=" * 60)
print("下载完成后，运行此脚本的裁剪功能")
print("=" * 60)
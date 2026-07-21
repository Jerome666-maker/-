"""
宜丰工业园区风险评估 - 完整数据版汇报Word文档
整合OSM道路、ESA WorldCover、WorldPop人口密度
"""
import pandas as pd
import numpy as np
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
import os

# 路径配置
OUTPUT_DIR = r"C:\Users\ASUS\Desktop\快刊_宜丰实验\outputs"
DATA_DIR = r"C:\Users\ASUS\Desktop\快刊_宜丰实验\原始数据"

# 加载完整实验结果
result_file = os.path.join(OUTPUT_DIR, '宜丰工业园区完整分析结果_20260710.xlsx')
risk_df = pd.read_excel(result_file)

# 创建Word文档
doc = Document()

# 设置默认字体
style = doc.styles['Normal']
style.font.name = '宋体'
style._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
style.font.size = Pt(11)

# 标题
title = doc.add_heading('宜丰工业园区突发水污染事件风险评估', 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER

# 副标题
subtitle = doc.add_paragraph()
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = subtitle.add_run('—— 完整数据版风险评估报告 ——')
run.font.size = Pt(14)

# 日期
date_para = doc.add_paragraph()
date_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
date_run = date_para.add_run('报告日期：2026年7月10日')
date_run.font.size = Pt(10)

doc.add_paragraph()

# ==================== 一、项目背景 ====================
doc.add_heading('一、项目背景', level=1)
doc.add_paragraph('宜丰工业园区位于江西省宜春市宜丰县，是以锂电新能源为首位产业的化工园区。')
doc.add_paragraph('2022年11月，锦江流域发生铊污染事件，经调查认定由宜丰工业园区内某企业违法排污导致。事件造成锦江干流沿线3个集中式饮用水水源地铊浓度超标。')
doc.add_paragraph('本次风险评估整合了多源空间数据（OSM道路网、ESA土地利用、WorldPop人口密度），构建了更为精确的环境风险空间耦合模型。')

# ==================== 二、数据来源 ====================
doc.add_heading('二、空间数据来源', level=1)

doc.add_paragraph('本报告使用的空间数据来源：')

# 数据来源表格
table1 = doc.add_table(rows=5, cols=3)
table1.style = 'Table Grid'
table1.alignment = WD_TABLE_ALIGNMENT.CENTER

headers = ['数据名称', '来源', '分辨率/精度']
for i, h in enumerate(headers):
    cell = table1.rows[0].cells[i]
    cell.text = h
    cell.paragraphs[0].runs[0].bold = True

data_sources = [
    ('OSM道路网', 'OpenStreetMap', '矢量数据，共472条道路'),
    ('ESA WorldCover', '欧洲空间局', '10m分辨率'),
    ('WorldPop人口密度', 'WorldPop', '1km分辨率'),
    ('SRTM地形数据', 'NASA CGIAR', '30m分辨率'),
]

for i, (name, source, res) in enumerate(data_sources):
    table1.rows[i+1].cells[0].text = name
    table1.rows[i+1].cells[1].text = source
    table1.rows[i+1].cells[2].text = res

doc.add_paragraph()

# ==================== 三、空间分析结果 ====================
doc.add_heading('三、空间数据分析结果', level=1)

doc.add_heading('3.1 道路网络分析', level=2)
doc.add_paragraph('研究区（114.75°E-114.95°E, 28.28°N-28.45°N）内道路分析结果：')
doc.add_paragraph('• 道路总数量：472条')
doc.add_paragraph('• 道路总长度：约5度经纬距')
doc.add_paragraph('• 道路网密度：146.6（度经纬距/平方度）')
p = doc.add_paragraph()
run = p.add_run('道路密度分析用于评估污染物扩散的可达性和应急响应路线。')
run.italic = True

doc.add_heading('3.2 土地利用分析', level=2)
doc.add_paragraph('基于ESA WorldCover 2020数据的土地利用分类结果：')

# 土地利用表格
table2 = doc.add_table(rows=5, cols=2)
table2.style = 'Table Grid'
table2.alignment = WD_TABLE_ALIGNMENT.CENTER

table2.rows[0].cells[0].text = '土地利用类型'
table2.rows[0].cells[1].text = '占比'
table2.rows[0].cells[0].paragraphs[0].runs[0].bold = True
table2.rows[0].cells[1].paragraphs[0].runs[0].bold = True

land_use = [
    ('农田 (Cropland)', '22.7%'),
    ('城市建筑 (Urban)', '6.5%'),
    ('水体 (Water)', '1.9%'),
    ('森林 (Forest)', '其余'),
]

for i, (lulc, pct) in enumerate(land_use):
    table2.rows[i+1].cells[0].text = lulc
    table2.rows[i+1].cells[1].text = pct

doc.add_paragraph()
p = doc.add_paragraph()
run = p.add_run('城市建筑区域占比6.5%，主要分布在园区中心；农田占比22.7%，主要分布在园区周边。')
run.italic = True

doc.add_heading('3.3 人口暴露分析', level=2)
doc.add_paragraph('基于WorldPop 2020数据的人口密度分析：')
doc.add_paragraph('• 总人口指数：154,745')
doc.add_paragraph('• 最大人口密度：6,932（人/km²）')
p = doc.add_paragraph()
run = p.add_run('人口密度分析用于评估环境风险事件对周边居民的潜在影响。')
run.italic = True

# ==================== 四、风险评估结果 ====================
doc.add_heading('四、综合风险指数评估结果', level=1)

doc.add_paragraph('综合风险指数整合了RSI（风险源强度）、道路距离因子、人口暴露因子、土地利用风险因子四个维度。')

doc.add_heading('4.1 高风险企业', level=2)
top5 = risk_df.nlargest(5, 'RSI')[['企业名称', 'RSI', '综合风险指数']]

table3 = doc.add_table(rows=6, cols=4)
table3.style = 'Table Grid'
table3.alignment = WD_TABLE_ALIGNMENT.CENTER

for i, header in enumerate(['排名', '企业名称', 'RSI', '综合风险指数']):
    cell = table3.rows[0].cells[i]
    cell.text = header
    cell.paragraphs[0].runs[0].bold = True

for i, (_, row) in enumerate(top5.iterrows()):
    table3.rows[i+1].cells[0].text = str(i+1)
    table3.rows[i+1].cells[1].text = str(row['企业名称'])[:15]
    table3.rows[i+1].cells[2].text = f"{row['RSI']:.2f}"
    table3.rows[i+1].cells[3].text = f"{row['综合风险指数']:.3f}"

doc.add_paragraph()
doc.add_paragraph('说明：综合风险指数范围0-1，值越高风险越大。')

doc.add_heading('4.2 风险分布特征', level=2)

# 风险统计
rsi_max = risk_df['RSI'].max()
rsi_min = risk_df['RSI'].min()
cri_max = risk_df['综合风险指数'].max()
cri_min = risk_df['综合风险指数'].min()

doc.add_paragraph(f'• RSI风险源强度范围：{rsi_min:.2f} - {rsi_max:.2f}')
doc.add_paragraph(f'• 综合风险指数范围：{cri_min:.3f} - {cri_max:.3f}')
doc.add_paragraph(f'• 高风险企业数量（RSI>10）：{len(risk_df[risk_df["RSI"]>10])}家')

# ==================== 五、结论 ====================
doc.add_heading('五、结论', level=1)

doc.add_paragraph('1. 空间数据整合完成：')
doc.add_paragraph('   • 成功加载OSM道路网、ESA WorldCover、WorldPop人口密度数据')
doc.add_paragraph('   • 道路网密度146.6，城市建筑占6.5%，人口暴露指数154,745')

doc.add_paragraph('2. 风险评估结果：')
doc.add_paragraph('   • 识别出高风险企业5家')
doc.add_paragraph('   • 综合风险指数范围0.337-0.893')

doc.add_paragraph('3. 方法论贡献：')
doc.add_paragraph('   • 提出了整合多源空间数据的风险评估框架')
doc.add_paragraph('   • 为化工园区环境风险评估提供了可复制的技术路线')

doc.add_paragraph()
p = doc.add_paragraph()
run = p.add_run('报告生成时间：2026年7月10日')
run.italic = True

# 保存文档
output_path = r"C:\Users\ASUS\Desktop\宜丰工业园区风险评估_完整数据版_20260710.docx"
doc.save(output_path)
print(f"Word文档已生成: {output_path}")
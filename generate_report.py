"""
宜丰工业园区风险评估 - 阶段汇报Word文档生成
"""
import pandas as pd
import numpy as np
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
import os
from datetime import datetime

# 加载数据
xl = pd.ExcelFile(r"C:\Users\ASUS\Desktop\快刊_宜丰实验\outputs\宜丰工业园区分析结果_20260705_190239.xlsx")
data = {sheet: pd.read_excel(xl, sheet_name=sheet) for sheet in xl.sheet_names}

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
run = subtitle.add_run('—— 阶段汇报 ——')
run.font.size = Pt(14)

# 日期
date_para = doc.add_paragraph()
date_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
date_run = date_para.add_run('汇报日期：2026年7月6日')
date_run.font.size = Pt(10)

doc.add_paragraph()

# 一、项目背景
doc.add_heading('一、项目背景', level=1)
p = doc.add_paragraph()
p.add_run('宜丰工业园区位于江西省宜春市宜丰县，是以锂电新能源为首位产业的化工园区。')
doc.add_paragraph('2022年11月，锦江流域发生铊污染事件，经调查认定由宜丰工业园区内某企业违法排污导致。事件造成锦江干流沿线3个集中式饮用水水源地铊浓度超标。')
doc.add_paragraph('本次风险评估旨在构建园区突发水污染事件环境应急三级防控体系，识别高风险企业和关键应急设施，为"一园一策一图"工作提供技术支撑。')

# 二、数据来源
doc.add_heading('二、数据来源', level=1)
doc.add_paragraph('数据来源于《江西宜丰工业园区突发水污染事件"一园一策一图"多级防控体系运转方案》（生态环境部华南环境科学研究所，2025年8月），共提取10类关键数据：')

# 数据表格
table1 = doc.add_table(rows=11, cols=3)
table1.style = 'Table Grid'
table1.alignment = WD_TABLE_ALIGNMENT.CENTER

headers = ['数据类别', '数据量', '主要内容']
for i, header in enumerate(headers):
    cell = table1.rows[0].cells[i]
    cell.text = header
    cell.paragraphs[0].runs[0].bold = True

data_info = [
    ('企业信息', '15家', '企业名称、位置、类型、风险等级'),
    ('下游敏感目标', '4个', '饮用水水源地、跨市界断面'),
    ('公共雨水排口', '13个', '位置、排放去向、接纳企业'),
    ('中间水池', '4个', '容积、接入企业、监测指标'),
    ('闸坝', '6个', '位置、控制方式'),
    ('临时筑坝点', '3个', '位置、应对企业'),
    ('临时投药点', '9个', '位置、应对情况'),
    ('临时应急空间', '4处', '可用容量、位置'),
    ('企业事故应急池', '15个', '容积、闸阀类型'),
    ('企间互联互通', '7组', '互通建议、保障方案'),
]

for i, row_data in enumerate(data_info):
    for j, cell_data in enumerate(row_data):
        table1.rows[i+1].cells[j].text = cell_data

doc.add_paragraph()

# 三、评估方法
doc.add_heading('三、评估方法', level=1)

doc.add_heading('3.1 风险源强度指数（RSI）', level=2)
doc.add_paragraph('RSI = 风险权重 × ln(应急空间+1) × 状态系数')
doc.add_paragraph('• 风险权重：重大=5，较大=3，一般=1')
doc.add_paragraph('• 状态系数：投产企业=1，停产企业=0.3')

doc.add_heading('3.2 敏感目标脆弱性指数（VI）', level=2)
doc.add_paragraph('VI = 基础脆弱性 × 距离衰减')
doc.add_paragraph('• 饮用水水源地基础脆弱性=10，跨市界断面=5')
doc.add_paragraph('• 距离衰减考虑污染物随水流迁移的自然消散')

doc.add_heading('3.3 空间耦合风险指数（SCRI）', level=2)
doc.add_paragraph('SCRI = Σ(风险源强度) × 距离衰减因子')
doc.add_paragraph('综合考虑风险源排放强度和敏感目标脆弱性的空间耦合关系')

doc.add_heading('3.4 应急响应优先级指数（ERPI）', level=2)
doc.add_paragraph('ERPI = 0.4×风险得分 + 0.35×暴露度 + 0.25×响应难度')
doc.add_paragraph('• 一级重点响应区：ERPI ≥ 0.7')
doc.add_paragraph('• 二级快速预警区：0.4 ≤ ERPI < 0.7')
doc.add_paragraph('• 三级常规巡查区：ERPI < 0.4')

# 四、评估结果
doc.add_heading('四、评估结果', level=1)

doc.add_heading('4.1 高风险企业识别', level=2)
doc.add_paragraph('基于RSI计算结果，识别出6家高风险企业（RSI > 10）：')

risk_df = data['风险源强度']
top_companies = risk_df.nlargest(6, 'RSI')[['企业名称', '环境风险等级', 'RSI']]

table2 = doc.add_table(rows=7, cols=3)
table2.style = 'Table Grid'
table2.alignment = WD_TABLE_ALIGNMENT.CENTER

headers2 = ['排名', '企业名称', 'RSI']
for i, header in enumerate(headers2):
    cell = table2.rows[0].cells[i]
    cell.text = header
    cell.paragraphs[0].runs[0].bold = True

for i, (_, row) in enumerate(top_companies.iterrows()):
    table2.rows[i+1].cells[0].text = str(i+1)
    table2.rows[i+1].cells[1].text = str(row['企业名称'])
    table2.rows[i+1].cells[2].text = f"{row['RSI']:.2f}"

doc.add_paragraph()

doc.add_heading('4.2 高风险排口识别', level=2)
doc.add_paragraph('基于SCRI计算结果，识别出高风险雨水排口：')

scri_df = data['SCRI指数']
top_scri = scri_df.nlargest(3, 'SCRI')[['排口名称', 'SCRI', '排放去向']]

table3 = doc.add_table(rows=4, cols=3)
table3.style = 'Table Grid'
table3.alignment = WD_TABLE_ALIGNMENT.CENTER

headers3 = ['排名', '排口名称', 'SCRI']
for i, header in enumerate(headers3):
    cell = table3.rows[0].cells[i]
    cell.text = header
    cell.paragraphs[0].runs[0].bold = True

for i, (_, row) in enumerate(top_scri.iterrows()):
    table3.rows[i+1].cells[0].text = str(i+1)
    table3.rows[i+1].cells[1].text = f"{row['排口名称']} -> {row['排放去向']}"
    table3.rows[i+1].cells[2].text = f"{row['SCRI']:.2f}"

doc.add_paragraph()

doc.add_heading('4.3 应急响应优先级分区', level=2)
doc.add_paragraph('基于ERPI计算结果，园区公共雨水排口分为三个等级：')

erpi_df = data['ERPI分区']

table4 = doc.add_table(rows=4, cols=3)
table4.style = 'Table Grid'
table4.alignment = WD_TABLE_ALIGNMENT.CENTER

headers4 = ['分区等级', '排口数量', 'ERPI阈值']
for i, header in enumerate(headers4):
    cell = table4.rows[0].cells[i]
    cell.text = header
    cell.paragraphs[0].runs[0].bold = True

levels = [
    ('一级重点响应区', len(erpi_df[erpi_df['ERPI等级'] == '一级重点响应区']), '>= 0.7'),
    ('二级快速预警区', len(erpi_df[erpi_df['ERPI等级'] == '二级快速预警区']), '0.4-0.7'),
    ('三级常规巡查区', len(erpi_df[erpi_df['ERPI等级'] == '三级常规巡查区']), '< 0.4')
]

for i, (level, count, threshold) in enumerate(levels):
    table4.rows[i+1].cells[0].text = level
    table4.rows[i+1].cells[1].text = str(count)
    table4.rows[i+1].cells[2].text = threshold

doc.add_paragraph()
p = doc.add_paragraph()
run = p.add_run('重点关注：长新大道雨水排口2为一级重点响应区，接纳振盟、春兴、禾田、圣嘉乐、亚泰、倍鼎、永兴特钢、宜辉锂业等8家企业废水，需优先完善该区域防控设施。')
run.bold = True

# 五、风险驱动因素分析
doc.add_heading('五、风险驱动因素分析', level=1)
doc.add_paragraph('基于特征重要性分析，影响企业风险源强度的主要因素：')

importance_df = data['特征重要性']
table5 = doc.add_table(rows=4, cols=2)
table5.style = 'Table Grid'
table5.alignment = WD_TABLE_ALIGNMENT.CENTER

table5.rows[0].cells[0].text = '驱动因素'
table5.rows[0].cells[1].text = '与RSI相关性'
table5.rows[0].cells[0].paragraphs[0].runs[0].bold = True
table5.rows[0].cells[1].paragraphs[0].runs[0].bold = True

for i, (_, row) in enumerate(importance_df.iterrows()):
    table5.rows[i+1].cells[0].text = str(row['特征'])
    table5.rows[i+1].cells[1].text = f"{row['与RSI相关性']:.3f}"

doc.add_paragraph()
doc.add_paragraph('结论：风险权重（环境风险等级）是影响RSI的最主要因素，其次为应急空间容积和投产状态。')

# 六、数据需求
doc.add_heading('六、后续工作与数据需求', level=1)

doc.add_heading('6.1 现有工作完成情况', level=2)
doc.add_paragraph('✓ 数据结构化提取与清洗')
doc.add_paragraph('✓ 风险源强度(RSI)、敏感目标脆弱性(VI)计算')
doc.add_paragraph('✓ 空间耦合风险指数(SCRI)构建')
doc.add_paragraph('✓ 应急响应优先级(ERPI)分区')
doc.add_paragraph('✓ 多模型对比初步分析')

doc.add_heading('6.2 数据缺口', level=2)
doc.add_paragraph('为完成完整的快刊版实验，尚需以下数据：')

table6 = doc.add_table(rows=11, cols=3)
table6.style = 'Table Grid'
table6.alignment = WD_TABLE_ALIGNMENT.CENTER

headers6 = ['数据类型', '具体内容', '用途']
for i, header in enumerate(headers6):
    cell = table6.rows[0].cells[i]
    cell.text = header
    cell.paragraphs[0].runs[0].bold = True

data_gaps = [
    ('行政边界', '乡镇边界矢量图(.shp)', '空间分析底图，可从GeoBoundaries获取'),
    ('河网数据', 'HydroRIVERS全球河网', '风险传播路径分析'),
    ('道路数据', 'OpenStreetMap道路矢量', '应急响应路线分析'),
    ('遥感影像', 'Sentinel-2 L2A影像', '土地利用分类、NDVI计算'),
    ('土地覆被', 'ESA WorldCover 10m / GlobeLand30', '土地利用结构分析'),
    ('DEM数据', 'ALOS 12.5m / SRTM 30m', '地形分析、坡度提取'),
    ('人口数据', 'WorldPop人口密度栅格', '暴露度评估'),
    ('夜间灯光', 'NOAA VIIRS夜间灯光', '人类活动强度代理变量'),
    ('水质数据', '地方生态环境局监测断面数据', '外部验证'),
    ('敏感目标POI', 'OSM学校/医院POI点数据', '暴露敏感目标识别'),
]

for i, row_data in enumerate(data_gaps):
    for j, cell_data in enumerate(row_data):
        table6.rows[i+1].cells[j].text = cell_data

doc.add_paragraph()

doc.add_heading('6.3 后续实验计划', level=2)
doc.add_paragraph('1. 补充空间数据后，进行乡镇尺度风险评估')
doc.add_paragraph('2. 完成XGBoost+SHAP可解释性建模')
doc.add_paragraph('3. 进行空间交叉验证（解决空间自相关问题）')
doc.add_paragraph('4. 完成Bootstrap不确定性分析')
doc.add_paragraph('5. 制作GIS专题图（风险源核密度图、LISA聚类图、ERPI分区图）')
doc.add_paragraph('6. 基于水质数据进行外部验证')

# 七、结论
doc.add_heading('七、结论', level=1)
doc.add_paragraph('1. 江西永兴特钢、齐劲新材料、九岭锂业等企业风险最高，建议优先完善其应急防控设施。')
doc.add_paragraph('2. 长新大道雨水排口2为一级重点响应区，需重点监控和防控。')
doc.add_paragraph('3. 当前框架已跑通，但完整版分析需补充空间底图、遥感影像、水质验证数据等。')
doc.add_paragraph('4. 风险评估结果可为园区"一园一策一图"应急响应方案提供数据支撑。')

# 保存文档
output_path = r"C:\Users\ASUS\Desktop\宜丰工业园区风险评估_阶段汇报.docx"
doc.save(output_path)
print(f"Word文档已生成: {output_path}")

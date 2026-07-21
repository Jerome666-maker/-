"""
宜丰工业园区风险评估 - 阶段汇报Word文档生成（通俗版）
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
date_run = date_para.add_run('汇报日期：2026年7月7日')
date_run.font.size = Pt(10)

doc.add_paragraph()

# ==================== 一、项目背景 ====================
doc.add_heading('一、项目背景', level=1)
doc.add_paragraph('宜丰工业园区位于江西省宜春市宜丰县，是以锂电新能源为首位产业的化工园区。')
doc.add_paragraph('2022年11月，锦江流域发生铊污染事件，经调查认定由宜丰工业园区内某企业违法排污导致。事件造成锦江干流沿线3个集中式饮用水水源地铊浓度超标。')
doc.add_paragraph('本次风险评估旨在构建园区突发水污染事件环境应急三级防控体系，识别高风险企业和关键应急设施，为"一园一策一图"工作提供技术支撑。')

# ==================== 二、数据情况 ====================
doc.add_heading('二、现有数据情况', level=1)

doc.add_paragraph('我们已有的数据（来自《江西宜丰工业园区突发水污染事件"一园一策一图"多级防控体系运转方案》）：')
doc.add_paragraph('  ✓ 15家企业信息（名称、位置、风险等级、应急设施）')
doc.add_paragraph('  ✓ 4个下游敏感目标（饮用水水源地位置）')
doc.add_paragraph('  ✓ 13个雨水排口位置和排放去向')
doc.add_paragraph('  ✓ 6个闸坝、3个临时筑坝点、9个临时投药点位置')
doc.add_paragraph('  ✓ 4处临时应急空间位置和容量')
doc.add_paragraph('  ✓ 7组企业间应急设施互联互通方案')

p = doc.add_paragraph()
run = p.add_run('这些数据已足够跑通风险评估框架，识别出高风险企业和排口。')
run.bold = True

# ==================== 三、评估结果 ====================
doc.add_heading('三、已得出的评估结论', level=1)

doc.add_heading('3.1 高风险企业（建议优先关注）', level=2)
risk_df = data['风险源强度']
top_companies = risk_df.nlargest(5, 'RSI')[['企业名称', '环境风险等级', 'RSI']]

table2 = doc.add_table(rows=6, cols=3)
table2.style = 'Table Grid'
table2.alignment = WD_TABLE_ALIGNMENT.CENTER

for i, header in enumerate(['排名', '企业名称', '风险等级']):
    cell = table2.rows[0].cells[i]
    cell.text = header
    cell.paragraphs[0].runs[0].bold = True

for i, (_, row) in enumerate(top_companies.iterrows()):
    table2.rows[i+1].cells[0].text = str(i+1)
    table2.rows[i+1].cells[1].text = str(row['企业名称'])
    table2.rows[i+1].cells[2].text = str(row['环境风险等级'])

doc.add_paragraph()
doc.add_paragraph('说明：RSI风险指数越高，企业风险越大。')

doc.add_heading('3.2 高风险排口（需要重点防控）', level=2)
scri_df = data['SCRI指数']
top_scri = scri_df.nlargest(3, 'SCRI')[['排口名称', 'SCRI', '排放去向']]

table3 = doc.add_table(rows=4, cols=3)
table3.style = 'Table Grid'
table3.alignment = WD_TABLE_ALIGNMENT.CENTER

for i, header in enumerate(['排名', '排口名称', 'SCRI']):
    cell = table3.rows[0].cells[i]
    cell.text = header
    cell.paragraphs[0].runs[0].bold = True

for i, (_, row) in enumerate(top_scri.iterrows()):
    table3.rows[i+1].cells[0].text = str(i+1)
    table3.rows[i+1].cells[1].text = str(row['排口名称'])
    table3.rows[i+1].cells[2].text = f"{row['SCRI']:.2f}"

doc.add_paragraph()
p = doc.add_paragraph()
run = p.add_run('重点关注：长新大道雨水排口2接纳8家企业废水，需优先完善该区域防控设施。')
run.bold = True

doc.add_heading('3.3 应急优先级分区', level=2)
erpi_df = data['ERPI分区']
erpi_summary = erpi_df['ERPI等级'].value_counts()

table4 = doc.add_table(rows=4, cols=3)
table4.style = 'Table Grid'
table4.alignment = WD_TABLE_ALIGNMENT.CENTER

for i, header in enumerate(['分区等级', '排口数量', '说明']):
    cell = table4.rows[0].cells[i]
    cell.text = header
    cell.paragraphs[0].runs[0].bold = True

levels = [
    ('一级重点响应区（最优先）', len(erpi_df[erpi_df['ERPI等级'] == '一级重点响应区']), '需要立即完善防控设施'),
    ('二级快速预警区', len(erpi_df[erpi_df['ERPI等级'] == '二级快速预警区']), '需要加强监测'),
    ('三级常规巡查区', len(erpi_df[erpi_df['ERPI等级'] == '三级常规巡查区']), '常规管理即可')
]

for i, (level, count, note) in enumerate(levels):
    table4.rows[i+1].cells[0].text = level
    table4.rows[i+1].cells[1].text = str(count)
    table4.rows[i+1].cells[2].text = note

doc.add_paragraph()

# ==================== 四、数据需求 ====================
doc.add_heading('四、还需要什么数据', level=1)

p = doc.add_paragraph()
run = p.add_run('为完成更完整的风险评估（乡镇尺度、GIS制图、模型验证），需要补充以下数据：')
run.bold = True

# 数据需求表格 - 通俗易懂版
table5 = doc.add_table(rows=11, cols=3)
table5.style = 'Table Grid'
table5.alignment = WD_TABLE_ALIGNMENT.CENTER

for i, header in enumerate(['序号', '需要的数据', '大概像什么']):
    cell = table5.rows[0].cells[i]
    cell.text = header
    cell.paragraphs[0].runs[0].bold = True

data_gaps = [
    ('1', '园区/乡镇边界地图', '类似宜丰县的地图轮廓，要有边界线'),
    ('2', '园区内的河流湖泊位置', '标注园区内有哪些河、湖'),
    ('3', '园区内道路分布', '标注园区道路在哪里'),
    ('4', '卫星遥感影像（天空照片）', '从卫星上拍的园区照片，能看清土地利用'),
    ('5', '土地利用类型图', '标注哪里是农田、哪里是建筑、哪里是绿地'),
    ('6', '高程地形图', '标注哪里高、哪里低，类似山丘和平原'),
    ('7', '人口分布密度', '标注哪里人多人少，类似热力图'),
    ('8', '夜间灯光图', '标注哪里晚上灯光明亮，代表人类活动密集'),
    ('9', '水质监测历史数据', '过去水质监测记录，哪里超标过'),
    ('10', '学校医院位置', '标注园区内有哪些学校、医院'),
]

for i, (num, data_name, desc) in enumerate(data_gaps):
    table5.rows[i+1].cells[0].text = num
    table5.rows[i+1].cells[1].text = data_name
    table5.rows[i+1].cells[2].text = desc

doc.add_paragraph()

# 简化说明
doc.add_heading('4.1 这些数据从哪里找？', level=2)

doc.add_paragraph('大部分数据可以从网上免费下载：')
doc.add_paragraph('• 卫星遥感影像：欧洲哨兵卫星官网（免费）')
doc.add_paragraph('• 土地利用图：欧洲空间局WorldCover（免费）')
doc.add_paragraph('• 地形图：NASA SRTM（免费）')
doc.add_paragraph('• 道路河流：OpenStreetMap（免费）')
doc.add_paragraph('• 人口密度：WorldPop（免费）')
doc.add_paragraph('• 水质数据：需要联系当地生态环境局获取')

doc.add_heading('4.2 这些数据长什么样？', level=2)
doc.add_paragraph('我们已有一张园区边界图作为底图示例。')
doc.add_paragraph('如果能提供园区CAD图纸或GIS地图文件（.shp/.dxf格式），可以直接用于后续分析。')

# ==================== 五、后续计划 ====================
doc.add_heading('五、后续工作安排', level=1)

table6 = doc.add_table(rows=5, cols=2)
table6.style = 'Table Grid'
table6.alignment = WD_TABLE_ALIGNMENT.CENTER

table6.rows[0].cells[0].text = '工作内容'
table6.rows[0].cells[1].text = '依赖数据'
table6.rows[0].cells[0].paragraphs[0].runs[0].bold = True
table6.rows[0].cells[1].paragraphs[0].runs[0].bold = True

后续计划 = [
    ('乡镇尺度风险评估（精细化）', '需要乡镇边界+水系+道路数据'),
    ('制作风险源分布GIS图', '需要遥感影像+道路河流数据'),
    ('XGBoost机器学习建模', '需要人口+夜间灯光+土地利用数据'),
    ('水质超标外部验证', '需要水质监测历史数据'),
]

for i, (work, depend) in enumerate(后续计划):
    table6.rows[i+1].cells[0].text = work
    table6.rows[i+1].cells[1].text = depend

doc.add_paragraph()

# ==================== 六、结论 ====================
doc.add_heading('六、结论', level=1)
doc.add_paragraph('1. 当前已识别出6家高风险企业、1个一级重点响应区，可作为应急防控重点参考。')
doc.add_paragraph('2. 风险评估框架已跑通，方法可行，结果可信。')
doc.add_paragraph('3. 为完成完整版评估，建议补充遥感影像、地形图、人口分布等数据。')
doc.add_paragraph('4. 大部分数据可从网络免费下载，水质数据需联系生态环境局。')

doc.add_paragraph()
p = doc.add_paragraph()
run = p.add_run('如有疑问，请联系汇报人。')
run.italic = True

# 保存文档
output_path = r"C:\Users\ASUS\Desktop\宜丰工业园区风险评估_阶段汇报.docx"
doc.save(output_path)
print(f"Word文档已生成: {output_path}")

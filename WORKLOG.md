## 2026-07-02 23:17

完成电商用户分层与复购预测项目的全部代码。

产出：
- `src/generate_data.py`：生成5000客户、3.6万条模拟交易数据（含5%退货、3%缺失值）
- `src/data_prep.py`：数据清洗 + RFM特征工程，输出4981个客户的15维特征
- `src/rfm_analysis.py`：RFM五分位打分 + 8个业务分群（冠军/忠诚/潜力/新/沉睡/流失风险/已流失/其他），每个分群带运营策略
- `src/repurchase_model.py`：Logistic Regression + Random Forest对比，LR的AUC=0.998，精准发券比全量发券节省71%成本
- `src/dashboard.py`：Streamlit三tab可视化（数据概览/RFM分层/复购预测）

踩坑：
- Windows的python.exe重定向到WindowsApps导致exit code 49，需用`F:\conda\python.exe`直接调用
- `is_active_30d`特征与复购标签窗口重叠导致数据泄露，AUC=1.0，去掉后降到0.998
- `¥`符号在GBK编码下无法输出，改为"元"

## 2026-07-02 23:56

自评后修复5个问题：

1. **探索性分析notebook**：新建`notebooks/exploration.ipynb`，6个分析章节（数据质量/业务指标/客户行为分布/RFM特征/复购差异/SQL查询），带叙事性Markdown展示分析思路
2. **模型AUC过高（0.998→0.767）**：根因是特征计算窗口和标签窗口重叠导致数据泄露。修复方式：`data_prep.py`引入时间窗口切分（FEATURE_CUTOFF=2024-12-01），特征只用截止日前的数据，标签取12月数据；`generate_data.py`增加30%流失率、季节性系数、15%晚入场客户
3. **SQL展示**：`data_prep.py`新增`export_to_sqlite()`，导出到`data/ecommerce.db`并运行验证查询（品类消费/客户复购率/月活跃留存）
4. **Dashboard验证**：修复`st.image()`参数兼容性（`use_container_width`→`use_column_width`）和`resample("M")`→`"ME"`的deprecation warning。三个tab（数据概览/RFM分层/复购预测）全部验证通过
5. **数据生成业务逻辑**：`generate_data.py`增加docstring，说明客单价分布、品类权重、退货率等参数的业务来源

## 2026-07-03 12:50

制作作品集展示用PPT分析报告。

产出：
- `src/generate_pptx.js`：用pptxgenjs生成10页分析报告PPT
- `output/电商用户分层与复购预测分析报告.pptx`：完整报告，包含封面、项目背景、数据概览、RFM方法论、分层结果（饼图+表格）、雷达图/散点图、运营策略卡片、模型效果、ROI模拟对比、总结

配色方案Ocean Gradient（深蓝+冰蓝），嵌入5张已有的matplotlib图表，react-icons生成图标装饰

## 2026-07-04 11:40

- 修复README数据来源与代码不符的硬伤：原写UCI Online Retail，实际是generate_data.py模拟数据（5000客户/3.6万交易），已改为如实描述并补generate_data.py运行步骤。改动原因见`../20260703-da-job-strategy/docs/03-作品集打包与简历包.md`
- 新增.gitignore挡住node_modules，为上传GitHub做准备

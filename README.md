# 电商用户分层与复购预测

## 做什么

基于电商交易数据，做RFM用户分层 + 复购概率预测模型，输出用户分群画像和运营策略建议。完整走一遍「数据清洗→特征工程→分层→建模→策略建议→可视化Dashboard」的业务闭环。

## 怎么跑

```bash
# 安装依赖
pip install -r requirements.txt

# 0. 生成模拟交易数据
python src/generate_data.py

# 1. 数据清洗和特征工程
python src/data_prep.py

# 2. RFM分层分析
python src/rfm_analysis.py

# 3. 复购预测模型
python src/repurchase_model.py

# 4. 启动可视化Dashboard
streamlit run src/dashboard.py
```

## 目录结构

```
├── data/
│   ├── raw/              # 原始数据（generate_data.py生成的模拟交易数据）
│   └── processed/        # 清洗后的数据
├── notebooks/
│   └── exploration.ipynb # 探索性分析
├── src/
│   ├── data_prep.py      # 数据清洗和特征工程
│   ├── rfm_analysis.py   # RFM分层
│   ├── repurchase_model.py # 复购预测模型
│   └── dashboard.py      # Streamlit可视化
├── output/               # 图表和分析报告
├── requirements.txt
└── README.md
```

## 数据来源

`src/generate_data.py`生成的模拟数据：5000客户、3.6万+条交易记录，含5%退货和3%缺失值。客单价分布、品类权重、退货率等参数的业务依据见该脚本docstring。选择模拟数据是为了完整控制数据质量问题（退货、缺失、时间窗口）用于演示清洗和特征工程流程，模拟逻辑透明可查。

## 依赖

- Python 3.10+
- pandas, numpy
- scikit-learn
- matplotlib, seaborn, plotly
- streamlit

## 备注

作品集项目，面试时重点讲：RFM各层的业务含义、分层后的运营动作差异、模型选择逻辑回归而非复杂模型的原因。

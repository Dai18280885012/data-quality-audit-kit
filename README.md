# Data Quality Audit Kit

一个通用的数据质量审计示例：字段标准化、主键去重、关联完整性检查与异常明细输出。

```bash
pip install -r requirements.txt
python audit.py --left orders.csv --right customers.csv --key customer_id --output-dir output
```

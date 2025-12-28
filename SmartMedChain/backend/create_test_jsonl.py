"""
测试 JSONL 文件上传 - 创建小样本测试
"""
import json
import os

# 创建一个小的测试 JSONL 文件
test_data = [
    {
        "instruction": [["什么是高血压"]],
        "output": ["高血压是指在未使用降压药物的情况下，非同日3次测量血压，收缩压≥140mmHg和（或）舒张压≥90mmHg。高血压是最常见的慢性病之一。"]
    },
    {
        "instruction": [["糖尿病的症状"]],
        "output": ["糖尿病的主要症状包括：多饮、多尿、多食和体重减轻（即'三多一少'）。部分患者还可能出现视力模糊、疲劳乏力、伤口愈合缓慢等症状。"]
    },
    {
        "instruction": [["如何预防心脏病"]],
        "output": ["预防心脏病的方法包括：1. 健康饮食，减少饱和脂肪和胆固醇摄入；2. 定期运动；3. 戒烟限酒；4. 控制体重；5. 管理压力；6. 定期体检，监测血压、血糖和血脂。"]
    }
]

# 保存为 JSONL 文件
output_file = "documents/test_medical.jsonl"
with open(output_file, 'w', encoding='utf-8') as f:
    for item in test_data:
        f.write(json.dumps(item, ensure_ascii=False) + '\n')

print(f"✅ 创建测试文件: {output_file}")
print(f"📊 记录数: {len(test_data)}")

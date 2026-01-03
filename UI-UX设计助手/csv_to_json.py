#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
将CSV数据文件转换为JSON格式
"""

import csv
import json
import os
from pathlib import Path

# 定义数据目录和目标目录
DATA_DIR = Path(".shared/ui-ux-pro-max/data")
TARGET_DIR = Path("static/data")

# 确保目标目录存在
TARGET_DIR.mkdir(parents=True, exist_ok=True)

# 转换单个CSV文件为JSON
def convert_csv_to_json(csv_path, json_path):
    """将单个CSV文件转换为JSON格式"""
    data = []
    
    with open(csv_path, 'r', encoding='utf-8') as csv_file:
        csv_reader = csv.DictReader(csv_file)
        for row in csv_reader:
            # 移除空值
            cleaned_row = {k: v for k, v in row.items() if v}
            data.append(cleaned_row)
    
    with open(json_path, 'w', encoding='utf-8') as json_file:
        json.dump(data, json_file, ensure_ascii=False, indent=2)
    
    print(f"✓ 转换完成: {csv_path.name} → {json_path.name}")

# 转换所有CSV文件
def convert_all_csv():
    """转换所有CSV文件，包括stacks子目录中的文件"""
    # 转换根目录下的CSV文件
    for csv_file in DATA_DIR.glob("*.csv"):
        json_file = TARGET_DIR / f"{csv_file.stem}.json"
        convert_csv_to_json(csv_file, json_file)
    
    # 转换stacks子目录下的CSV文件
    stacks_dir = DATA_DIR / "stacks"
    if stacks_dir.exists():
        target_stacks_dir = TARGET_DIR / "stacks"
        target_stacks_dir.mkdir(exist_ok=True)
        
        for csv_file in stacks_dir.glob("*.csv"):
            json_file = target_stacks_dir / f"{csv_file.stem}.json"
            convert_csv_to_json(csv_file, json_file)

if __name__ == "__main__":
    print("开始转换CSV文件到JSON格式...")
    convert_all_csv()
    print("\n🎉 所有CSV文件转换完成！")

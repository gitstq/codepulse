"""
示例Python模块 - 展示CodePulse统计功能
This is a sample module demonstrating various Python features
"""

import os
import json
from typing import List, Dict, Optional

class DataProcessor:
    """数据处理类"""
    
    def __init__(self, name: str):
        self.name = name
        self.data = []
    
    def process(self, items: List[str]) -> List[Dict]:
        """处理数据项"""
        results = []
        for item in items:
            results.append({
                'name': item,
                'processed': True,
                'timestamp': self.get_timestamp()
            })
        return results
    
    def get_timestamp(self) -> str:
        """获取当前时间戳"""
        import datetime
        return datetime.datetime.now().isoformat()

def calculate_stats(numbers: List[int]) -> Dict[str, int]:
    """
    计算数字列表的统计信息
    
    Args:
        numbers: 数字列表
    
    Returns:
        包含平均值、最大值、最小值的字典
    """
    if not numbers:
        return {'average': 0, 'max': 0, 'min': 0}
    
    return {
        'average': sum(numbers) // len(numbers),
        'max': max(numbers),
        'min': min(numbers)
    }

def filter_data(data: List[Dict], key: str, value: any) -> List[Dict]:
    """根据键值过滤数据"""
    return [item for item in data if item.get(key) == value]

def save_to_file(data: Dict, filepath: str) -> bool:
    """保存数据到JSON文件"""
    try:
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
        return True
    except Exception as e:
        print(f"Error saving file: {e}")
        return False

# 全局配置
CONFIG = {
    'debug': True,
    'version': '1.0.0',
    'max_items': 1000
}

def main():
    """主函数"""
    processor = DataProcessor("test")
    test_data = ['item1', 'item2', 'item3']
    results = processor.process(test_data)
    
    stats = calculate_stats([1, 2, 3, 4, 5])
    print(f"Stats: {stats}")
    
    return results

if __name__ == '__main__':
    main()

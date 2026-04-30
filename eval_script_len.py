import json
import os
import yaml
import numpy as np
from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional
import warnings
warnings.filterwarnings('ignore')

def count_non_comment_lines(content):
    """
    统计文件中非注释行和非空行的数量
    """
    if not content:
        return 0
    lines = content.split('\n')
    count = 0
    for line in lines:
        stripped_line = line.strip()
        if stripped_line and not stripped_line.startswith('#'):
            count += 1
    return count

def read_file_content(file_path):
    """
    读取文件内容，如果文件不存在则返回空字符串
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        print(f"警告: 文件不存在 {file_path}")
        return ""
    except Exception as e:
        print(f"警告: 读取文件 {file_path} 时出错 - {e}")
        return ""

def process_id(target_id, base_path):
    """
    处理单个ID，返回该ID对应的两个文件的长度和
    """
    folder_path = os.path.join(base_path, f"{target_id}/attempt_1/question_0/")
    py_file_path = os.path.join(folder_path, "final_corrected_code.py")
    yaml_file_path = os.path.join(folder_path, "final_corrected_output.yaml")
    
    # 读取文件内容
    py_content = read_file_content(py_file_path)
    yaml_content = read_file_content(yaml_file_path)
    
    # 统计行数
    py_lines = count_non_comment_lines(py_content)
    yaml_lines = count_non_comment_lines(yaml_content)
    total_lines = py_lines + yaml_lines
    
    print(f"ID: {target_id} - Python: {py_lines}行, YAML: {yaml_lines}行, 总计: {total_lines}行")
    
    return total_lines

def analyze_diversity(id_list: List[str], base_path: str, skip_ids: List[str] = None):
    """
    主分析函数，接收ID列表并进行基础行数统计
    """
    if skip_ids is None:
        skip_ids = []
    
    line_counts = []
    processed_ids = []
    
    print("开始处理ID列表...")
    print(f"总共提供 {len(id_list)} 个ID")
    
    for current_id in id_list:
        if current_id in skip_ids:
            print(f"跳过ID: {current_id}")
            continue
        
        total_lines = process_id(current_id, base_path)
        
        if total_lines > 0:
            line_counts.append(total_lines)
            processed_ids.append(current_id)
        else:
            print(f"ID: {current_id} 的文件内容为空，不计入统计")
    
    results = {}
    if line_counts:
        average_lines = sum(line_counts) / len(line_counts)
        print("\n" + "="*50)
        print("【基本统计信息】")
        print(f"处理的ID数量: {len(line_counts)}")
        print(f"跳过的ID数量: {len(skip_ids)}")
        print(f"所有ID的总长度和: {sum(line_counts)}")
        print(f"平均长度和: {average_lines:.2f}")
        print("="*50)
        
        # 显示详细统计
        print("\n【详细ID处理列表】")
        for i, (idx, count) in enumerate(zip(processed_ids, line_counts), 1):
            print(f"{i}. {idx} - 长度和: {count}")
        
        # 保存结果到文件
        output_file = "analysis_results.json"
        results = {
            "basic_stats": {
                "processed_count": len(line_counts),
                "skipped_count": len(skip_ids),
                "total_lines": sum(line_counts),
                "average_lines": float(average_lines)
            },
            "processed_ids": processed_ids,
            "line_counts": line_counts
        }
        
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
            print(f"\n结果已保存到 {output_file}")
        except Exception as e:
            print(f"保存结果失败: {e}")
            
    else:
        print("没有找到有效的ID进行处理")
    
    return results

def main():
    """
    主函数 - 直接定义要处理的ID列表
    """
    id_list = ['logicpro_lc2341_0', 'logicpro_lc2392_0', 'logicpro_lc800_0','logicpro_lc2325_0', 'logicpro_lc252_0', 'logicpro_lc267_0', 'logicpro_lc519_0', 'logicpro_lc255_0', 'logicpro_lc101_0', 'logicpro_lc733_0', 'logicpro_lc860_0', 'logicpro_lc1032_0', 'logicpro_lc240_0', 'logicpro_lc263_0', 'logicpro_lc383_0', 'logicpro_lc2034_0', 'logicpro_lc1797_0', 'logicpro_lc640_0', 'logicpro_lc90_0', 'logicpro_lc2512_0', 'logicpro_lc2395_0', 'logicpro_lc2526_0', 'logicpro_lc2443_0', 'logicpro_lc470_0', 'logicpro_lc1197_0', 'logicpro_lc2456_0', 'logicpro_lc1253_0', 'logicpro_lc1958_0', 'logicpro_lc990_0', 'logicpro_lc241_0', 'logicpro_lc2128_0', 'logicpro_lc652_0', 'logicpro_lc51_0', 'logicpro_lc359_0', 'logicpro_lc2490_0', 'logicpro_lc542_0', 'logicpro_lc2005_0', 'logicpro_lc427_0', 'logicpro_lc1038_0', 'logicpro_lc2126_0', 'logicpro_lc1094_0', 'logicpro_lc2225_0', 'logicpro_lc1232_0', 'logicpro_lc2068_0', 'logicpro_lc1812_0', 'logicpro_lc338_0', 'logicpro_lc59_0', 'logicpro_lc1250_0', 'logicpro_lc1659_0', 'logicpro_lc2336_0', 'logicpro_lc78_0', 'logicpro_lc1106_0', 'logicpro_lc49_0', 'logicpro_lc2473_0', 'logicpro_lc2157_0', 'logicpro_lc1803_0', 'logicpro_lc1258_0', 'logicpro_lc292_0', 'logicpro_lc1981_0', 'logicpro_lc2373_0', 'logicpro_lc117_0', 'logicpro_lc1896_0', 'logicpro_lc1605_0', 'logicpro_lc1522_0', 'logicpro_lc1850_0', 'logicpro_lc48_0', 'logicpro_lc36_0', 'logicpro_lc391_0', 'logicpro_lc249_0', 'logicpro_lc1612_0', 'logicpro_lc1632_0', 'logicpro_lc657_0', 'logicpro_lc1329_0', 'logicpro_lc320_0', 'logicpro_lc289_0', 'logicpro_lc401_0', 'logicpro_lc742_0', 'logicpro_lc770_0', 'logicpro_lc806_0', 'logicpro_lc2326_0', 'logicpro_lc1447_0', 'logicpro_lc1134_0', 'logicpro_lc106_0', 'logicpro_lc2572_0', 'logicpro_lc271_0', 'logicpro_lc497_0', 'logicpro_lc2383_0', 'logicpro_lc1956_0', 'logicpro_lc507_0', 'logicpro_lc2430_0', 'logicpro_lc2319_0', 'logicpro_lc1994_0', 'logicpro_lc1942_0', 'logicpro_lc1268_0', 'logicpro_lc480_0', 'logicpro_lc43_0', 'logicpro_lc1861_0', 'logicpro_lc1489_0', 'logicpro_lc716_0', 'logicpro_lc1620_0']

    base_results_path = "./results_eval_data"
    
    skip_ids = []
    
    analyze_diversity(id_list, base_results_path, skip_ids)
    print("\n统计完成！")

if __name__ == "__main__":
    main()
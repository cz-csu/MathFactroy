import subprocess
import re
import os
import json

# 基础路径配置
input_root = f"./results_eval_data"
output_root = "./results"

# 汇总文件路径
summary_file = os.path.join(output_root, "all_results.jsonl")

# 跳过列表
skip_list = []

def get_data_list_from_jsonl(jsonl_path):
    """从jsonl文件中读取所有数据的id"""
    data_list = []
    
    if not os.path.exists(jsonl_path):
        print(f"❌ 找不到文件: {jsonl_path}")
        return data_list
    
    try:
        with open(jsonl_path, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line:  # 跳过空行
                    continue
                
                try:
                    data = json.loads(line)
                    if 'id' in data:
                        data_list.append(str(data['id']))  # 确保id是字符串类型
                    else:
                        print(f"⚠️ 第{line_num}行没有id字段: {line[:50]}...")
                except json.JSONDecodeError as e:
                    print(f"❌ 第{line_num}行JSON解析失败: {e}")
                    continue
        
        print(f"✅ 从{jsonl_path}读取到{len(data_list)}个id")
        return data_list
        
    except Exception as e:
        print(f"❌ 读取文件失败: {e}")
        return data_list

def extract_first_line_to_summary(item_output_file, summary_file, item_id):
    """从任务的输出文件中提取第一行并追加到汇总文件"""
    if not os.path.exists(item_output_file):
        print(f"⚠️ 找不到任务输出文件: {item_output_file}")
        return False
    
    try:
        with open(item_output_file, 'r', encoding='utf-8') as f:
            # 读取第一行（非空行）
            first_line = None
            for line in f:
                line = line.strip()
                if line:  # 跳过空行
                    first_line = line
                    break
        
        if first_line is None:
            print(f"⚠️ 任务输出文件为空: {item_output_file}")
            return False
        
        # 尝试解析JSON以确保是有效的
        try:
            json_data = json.loads(first_line)
            # 可选：添加item_id到数据中
            # json_data['source_item'] = item_id
            # first_line = json.dumps(json_data, ensure_ascii=False)
        except json.JSONDecodeError:
            print(f"⚠️ 第一行不是有效的JSON格式: {first_line[:50]}...")
            # 仍然继续，因为可能还是需要保存
        
        # 追加到汇总文件
        with open(summary_file, 'a', encoding='utf-8') as summary_f:
            summary_f.write(first_line + '\n')
        
        print(f"✅ 已提取第一行到汇总文件: {item_id}")
        return True
        
    except Exception as e:
        print(f"❌ 提取第一行时出错: {e}")
        return False

def init_summary_file(summary_file):
    """初始化汇总文件（如果存在则清空）"""
    try:
        # 确保输出目录存在
        os.makedirs(os.path.dirname(summary_file), exist_ok=True)
        
        # 清空或创建文件
        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write('')  # 创建空文件
        print(f"✅ 初始化汇总文件: {summary_file}")
    except Exception as e:
        print(f"❌ 初始化汇总文件失败: {e}")

def run_tasks():
    # 确保输出根目录存在
    if not os.path.exists(output_root):
        os.makedirs(output_root)
        print(f"创建输出目录: {output_root}")
    
    # 初始化汇总文件
    init_summary_file(summary_file)
    
    # 读取jsonl文件获取data_list
    jsonl_path = "./Logicpro_100.jsonl"
    all_data_list = get_data_list_from_jsonl(jsonl_path)
    
    # 过滤掉skip_list中的项
    data_list = [item for item in all_data_list if item not in skip_list]
    data_list =['logicpro_lc292', 'logicpro_lc2005', 'logicpro_lc2512', 'logicpro_lc1197', 'logicpro_lc383', 'logicpro_lc1942', 'logicpro_lc1797', 'logicpro_lc338', 'logicpro_lc507', 'logicpro_lc2157', 'logicpro_lc1134', 'logicpro_lc263', 'logicpro_lc1253']
    print(f"原始数据总数: {len(all_data_list)}")
    print(f"跳过列表数量: {len(skip_list)}")
    print(f"实际处理数量: {len(data_list)}")
    print(f"跳过项: {[item for item in all_data_list if item in skip_list]}")
    print("-" * 50)
    
    if not data_list:
        print("❌ 没有需要处理的数据")
        return
    
    successful_count = 0
    
    for item in data_list: 
        name_part = item  # 例如: buggy_tables
        n_part = 0    # 例如: 2
        
        # 1. 构建输入文件路径 (n+1 逻辑)
        question_num = int(n_part)
        input_file = os.path.join(
            input_root, 
            item, 
            "attempt_1", 
            f"question_{question_num}", 
            "final_corrected_output.yaml"
        )
        
        # 2. 构建输出文件路径 (name_n.jsonl)
        output_file = os.path.join(output_root, f"{item}.jsonl")
        
        # --- 可选：检测文件是否存在 ---
        if os.path.exists(output_file):
            print(f"⏩ 跳过: {item} (输出文件已存在)")
            continue
        # ---------------------------
        
        # 3. 组装并执行命令
        command = [
            "python", "translator.py",
            "-d", input_file,
            "-o", output_file,
            "-n","20"
        ]
        
        print(f"正在处理: {item}")
        print(f"执行命令: {' '.join(command)}")
        
        try:
            # shell=False 更安全，直接传递列表
            subprocess.run(command, check=True)
            print(f"✅ 处理完成: {item}")
            
            # 提取第一行到汇总文件
            if extract_first_line_to_summary(output_file, summary_file, item):
                successful_count += 1
            
        except subprocess.CalledProcessError as e:
            print(f"❌ 处理失败: {item}\n错误信息: {e}")
        except FileNotFoundError:
            print(f"❌ 找不到 translator.py 或输入文件: {input_file}")
            
        print("-" * 30)
    
    print("\n✅ 所有任务处理完毕。")
    print(f"成功处理并提取: {successful_count} 个任务")
    print(f"汇总文件位置: {summary_file}")
    
    # 显示汇总文件的统计信息
    if os.path.exists(summary_file):
        try:
            with open(summary_file, 'r', encoding='utf-8') as f:
                line_count = sum(1 for line in f if line.strip())
            print(f"汇总文件包含 {line_count} 行数据")
        except Exception as e:
            print(f"无法读取汇总文件统计: {e}")

if __name__ == "__main__":
    run_tasks()
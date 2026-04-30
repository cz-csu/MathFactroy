import os
import re
import asyncio
import json
import sys
import random
from typing import Optional, Tuple, List, Dict

# ================= 配置区域 =================

TOOL_PATH = "API工具脚本路径（你可以修改从你自己写的接口调用）"
sys.path.append(TOOL_PATH)

try:
    from ExternalApi import GPT5Client, DEEPSEEKClient
    print("成功导入 Client")
except ImportError:
    print(f"错误：无法从 {TOOL_PATH} 导入 ExternalApi。")
    exit(1)

# 数据文件夹路径
DATA_PATH = "./results"
# 输出文件夹
OUTPUT_DIR = "evaluation_results"
# 并发限制
CONCURRENCY_LIMIT = 5

# 最大重试次数
MAX_RETRIES = 5
# 重试基础等待时间(秒)
RETRY_DELAY = 2

# 要处理的ID列表
id_list =['logicpro_lc292', 'logicpro_lc2005', 'logicpro_lc2512', 'logicpro_lc1197', 'logicpro_lc383', 'logicpro_lc1942', 'logicpro_lc1797', 'logicpro_lc338', 'logicpro_lc507', 'logicpro_lc2157',  'logicpro_lc263', 'logicpro_lc1253']

# ================= 辅助函数 =================

def extract_balanced_braces(text: str, start_index: int) -> Optional[str]:
    """
    辅助函数：从 start_index 开始，寻找配对的闭合大括号，支持嵌套。
    """
    balance = 0
    if start_index >= len(text) or text[start_index] != '{':
        return None

    for i in range(start_index, len(text)):
        char = text[i]
        if char == '{':
            balance += 1
        elif char == '}':
            balance -= 1
            if balance == 0:
                return text[start_index+1:i]
    return None

def extract_box_content(text: str) -> Optional[str]:
    """
    从模型回答中提取\\boxed{}中的内容
    """
    if not text:
        return None
    
    candidates = []
    for match in re.finditer(r'\\box(?:ed)?\{', text):
        content = extract_balanced_braces(text, match.end() - 1)
        if content:
            candidates.append(content)
    
    if candidates:
        return candidates[-1].strip()

    hash_match = re.search(r'####\s*(.*)', text)
    if hash_match:
        return hash_match.group(1).strip()

    return None

def extract_verdict(text: str) -> bool:
    """
    从仲裁结果中提取是否通过的判断
    """
    if not text:
        return False
    # 提取 #output begin 到 #output end 之间的内容
    pattern_block = re.compile(r'#output begin(.*?)#output end', re.DOTALL | re.IGNORECASE)
    match_block = pattern_block.search(text)
    
    if match_block:
        content = match_block.group(1)
        # 只要包含 "通过：是" 或 "通过:是" 即认为通过
        if re.search(r'通过\s*[:：]\s*是', content):
            return True
    return False

def normalize_answer(answer: str) -> str:
    """
    标准化答案，去除空格、换行等，便于比较
    """
    if not answer:
        return ""
    # 去除首尾空格和换行
    answer = answer.strip()
    # 去除多余的空白字符
    answer = re.sub(r'\s+', ' ', answer)
    return answer

def compare_answers(model_answer: str, gt_answer: str) -> bool:
    """
    直接比较模型答案和标准答案（可选，作为仲裁的补充）
    """
    if not model_answer or not gt_answer:
        return False
    
    model_norm = normalize_answer(model_answer)
    gt_norm = normalize_answer(gt_answer)
    
    return model_norm == gt_norm

async def call_chat_api(client, messages: List[Dict]) -> str:
    """
    调用API，带重试机制
    """
    input_content = {'messages': messages}
    state = {"model_client": client}
    
    for attempt in range(MAX_RETRIES):
        try:
            response = await state["model_client"].text2text(input_content)
            
            content = ""
            if isinstance(response, dict) and 'content' in response:
                content = response['content']
            else:
                content = str(response)

            if not content or "Traceback" in content or "TimeoutError" in content:
                raise ValueError("API returned error trace or empty content")

            return content

        except Exception as e:
            wait_time = RETRY_DELAY * (2 ** attempt) + random.uniform(0, 1)
            print(f"⚠️ API 调用失败 (尝试 {attempt + 1}/{MAX_RETRIES}): {e} -> 等待 {wait_time:.2f}s 重试...")
            if attempt == MAX_RETRIES - 1:
                print("❌ 达到最大重试次数，放弃调用。")
                return ""
            await asyncio.sleep(wait_time)
            
    return ""

def load_jsonl_data(file_path: str) -> List[Dict]:
    """
    加载jsonl文件，返回包含problem和answer的字典列表
    """
    data = []
    if not os.path.exists(file_path):
        print(f"文件不存在: {file_path}")
        return data
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                try:
                    item = json.loads(line)
                    # 提取problem和answer字段
                    if 'problem' in item and 'answer' in item:
                        data.append({
                            'index': line_num,
                            'problem': item['problem'],
                            'answer': item['answer']
                        })
                    else:
                        print(f"警告: {file_path} 第{line_num}行缺少problem或answer字段")
                except json.JSONDecodeError as e:
                    print(f"错误: {file_path} 第{line_num}行JSON解析失败: {e}")
    except Exception as e:
        print(f"读取文件失败 {file_path}: {e}")
    
    return data

# ================= 核心处理逻辑 =================

async def process_question(sem, client, id_name: str, question_data: Dict) -> Tuple[str, int, bool, str]:
    """
    处理单个问题
    返回: (id_name, question_index, is_correct, reason)
    """
    async with sem:
        index = question_data['index']
        problem = question_data['problem']
        gt_answer = question_data['answer']
        
        print(f"🤖 [{id_name}] 开始处理第{index}题...")
        
        # --- 1. 第一轮：模型解题 ---
        messages = []
        solve_prompt = f"""{problem}

Please solve the above problem step by step. Put your final answer inside \\boxed{{}}. For example: \\boxed{{42}}.
"""
        messages.append({"role": "user", "content": solve_prompt})
        
        ans_content = await call_chat_api(client, messages)
        
        if not ans_content:
            print(f"❌ [{id_name}] 第{index}题: 模型解题API调用失败")
            return id_name, index, False, "模型解题API调用失败"
        
        # 提取模型答案
        model_answer = extract_box_content(ans_content)
        print(f"📝 [{id_name}] 第{index}题: 模型答案: {model_answer if model_answer else 'None'}")
        print(f"📝 [{id_name}] 第{index}题: 标准答案: {gt_answer[:100]}...")
        
        # 将第一轮回答加入历史
        messages.append({"role": "assistant", "content": ans_content})
        
        # --- 2. 构建仲裁 Prompt ---
        judge_prompt = f"""
以下是题目和标准答案：

【题目】：
{problem}

【标准答案】：
{gt_answer}

================================================================
【需要你进行仲裁的模型完整回答】：
{ans_content}
================================================================
请你判断模型回答的最终答案是否与标准答案一致。

注意：
1. 请关注模型最终给出的\\boxed{{}}中的答案
2. 如果模型答案与标准答案在数学上等价，视为一致
3. 如果模型答案正确但格式略有不同，也视为一致

#output begin  
答案一致：<是/否>  
正确答案来自：<模型/标准答案/两者均正确/两者均错误>  
通过：<是/否>  
评判原因：<简要说明判断依据>  
#output end 
"""
        messages.append({"role": "user", "content": judge_prompt})
        
        # --- 3. 调用仲裁 ---
        judge_resp = await call_chat_api(client, messages)
        
        is_correct = False
        reason = "仲裁失败"
        
        if judge_resp:
            # 保存详细日志
            try:
                output_dir = os.path.join(OUTPUT_DIR, id_name)
                os.makedirs(output_dir, exist_ok=True)
                output_filename = os.path.join(output_dir, f"question_{index}.txt")
                
                # 保存完整日志：题目、标准答案、模型回答、仲裁结果
                full_log_content = f"""
题目索引: {index}
{'='*60}
【题目】:
{problem}
{'='*60}
【标准答案】:
{gt_answer}
{'='*60}
【模型回答】:
{ans_content}
{'='*60}
【仲裁结果】:
{judge_resp}
"""
                with open(output_filename, "w", encoding="utf-8") as f:
                    f.write(full_log_content)
            except Exception as e:
                print(f"❌ [{id_name}] 第{index}题: 保存日志文件失败: {e}")
            
            # 提取仲裁结果
            if extract_verdict(judge_resp):
                is_correct = True
                reason = "仲裁通过"
                print(f"✅ [{id_name}] 第{index}题: 仲裁通过")
            else:
                # 如果仲裁未通过，尝试直接比较答案作为补充判断
                if model_answer and compare_answers(model_answer, gt_answer):
                    is_correct = True
                    reason = "答案匹配(仲裁未通过但答案匹配)"
                    print(f"⚠️ [{id_name}] 第{index}题: 仲裁未通过但答案匹配，判定为正确")
                else:
                    reason = "仲裁未通过"
                    print(f"❌ [{id_name}] 第{index}题: 仲裁未通过")
        else:
            # 仲裁API调用失败，尝试直接比较答案
            if model_answer and compare_answers(model_answer, gt_answer):
                is_correct = True
                reason = "答案匹配(仲裁API失败)"
                print(f"⚠️ [{id_name}] 第{index}题: 仲裁API失败但答案匹配，判定为正确")
            else:
                reason = "仲裁API调用失败"
                print(f"❌ [{id_name}] 第{index}题: 仲裁API调用失败")
        
        return id_name, index, is_correct, reason

async def process_id(sem, client, id_name: str) -> Dict:
    """
    处理单个ID的所有题目
    """
    # --- 1. 定位jsonl文件 ---
    jsonl_path = os.path.join(DATA_PATH, f"{id_name}.jsonl")
    
    if not os.path.exists(jsonl_path):
        print(f"错误: 文件不存在 {jsonl_path}")
        return {
            'id': id_name,
            'total': 0,
            'success': 0,
            'success_rate': 0,
            'details': []
        }
    
    # --- 2. 加载数据 ---
    questions = load_jsonl_data(jsonl_path)
    if not questions:
        print(f"错误: {jsonl_path} 没有有效数据")
        return {
            'id': id_name,
            'total': 0,
            'success': 0,
            'success_rate': 0,
            'details': []
        }
    
    print(f"\n📂 [{id_name}] 加载了 {len(questions)} 道题目")
    
    # --- 3. 处理所有题目 ---
    tasks = []
    for q_data in questions:
        tasks.append(asyncio.create_task(process_question(sem, client, id_name, q_data)))
    
    results = await asyncio.gather(*tasks)
    
    # --- 4. 统计结果 ---
    correct_count = 0
    details = []
    for id_name, index, is_correct, reason in results:
        details.append({
            'index': index,
            'is_correct': is_correct,
            'reason': reason
        })
        if is_correct:
            correct_count += 1
    
    success_rate = (correct_count / len(questions)) * 100 if questions else 0
    
    print(f"\n📊 [{id_name}] 统计: {correct_count}/{len(questions)} = {success_rate:.2f}%")
    
    return {
        'id': id_name,
        'total': len(questions),
        'success': correct_count,
        'success_rate': success_rate,
        'details': details
    }

# ================= 主程序 =================

async def main():
    if not os.path.exists(DATA_PATH):
        print(f"错误：基础路径不存在: {DATA_PATH}")
        return

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print(f"评估结果将保存至: {os.path.abspath(OUTPUT_DIR)}")
    
    print(f"待处理的ID数量: {len(id_list)}")
    print(f"ID列表: {id_list}")
    
    print("\n正在初始化 GPT5Client...")
    client = DEEPSEEKClient(
        app_id="5cafd46a3b2342b5a903afafc38d4aef",
        app_secret="iv+JZxHTQKrpYmxx1U9HNyXEjJNZcUhlBCkmT/lSYIE="
    )
    
    try:
        sem = asyncio.Semaphore(CONCURRENCY_LIMIT)
        
        tasks = []
        for id_name in id_list:
            tasks.append(asyncio.create_task(process_id(sem, client, id_name)))
        
        all_results = await asyncio.gather(*tasks)
        
        # --- 输出汇总结果 ---
        print("\n" + "="*80)
        print("最终评估结果汇总")
        print("="*80)
        
        total_questions = 0
        total_success = 0
        
        for result in all_results:
            print(f"\n【{result['id']}】")
            print(f"  题目总数: {result['total']}")
            print(f"  正确数量: {result['success']}")
            print(f"  成功率: {result['success_rate']:.2f}%")
            
            total_questions += result['total']
            total_success += result['success']
            
            # 输出详细错误信息 - 修复f-string语法错误
            failed_items = [d for d in result['details'] if not d['is_correct']]
            if failed_items:
                error_list = []
                for item in failed_items:
                    error_list.append(f"第{item['index']}题({item['reason']})")
                print(f"  错误题目: {error_list}")
        
        print("\n" + "="*80)
        overall_rate = (total_success / total_questions * 100) if total_questions > 0 else 0
        print(f"总计: {total_success}/{total_questions} = {overall_rate:.2f}%")
        print("="*80)
        
        # --- 保存汇总报告 ---
        summary_file = os.path.join(OUTPUT_DIR, "summary_report.txt")
        with open(summary_file, "w", encoding="utf-8") as f:
            f.write("评估结果汇总报告\n")
            f.write("="*80 + "\n\n")
            for result in all_results:
                f.write(f"ID: {result['id']}\n")
                f.write(f"  题目总数: {result['total']}\n")
                f.write(f"  正确数量: {result['success']}\n")
                f.write(f"  成功率: {result['success_rate']:.2f}%\n\n")
            f.write("="*80 + "\n")
            overall_rate = (total_success / total_questions * 100) if total_questions > 0 else 0
            f.write(f"总计: {total_success}/{total_questions} = {overall_rate:.2f}%\n")
        
        print(f"\n汇总报告已保存至: {summary_file}")

    finally:
        # 关闭连接资源
        print("\n正在关闭客户端连接...")
        if hasattr(client, "close"):
            if asyncio.iscoroutinefunction(client.close):
                await client.close()
            else:
                client.close()
        elif hasattr(client, "session") and client.session:
            if not client.session.closed:
                await client.session.close()
        
        print("客户端连接已关闭。")

if __name__ == "__main__":
    asyncio.run(main())
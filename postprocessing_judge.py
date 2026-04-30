import os
import re
import asyncio
import glob
import sys
import random
from typing import Optional, Tuple, List, Dict

# ================= 配置区域 =================

TOOL_PATH = "模型API调用脚本路径（你可以修改为你自己的调用方式）"
sys.path.append(TOOL_PATH)

try:
    from ExternalApi import GPT5Client, DEEPSEEKClient
    print("成功导入 Client")
except ImportError:
    print(f"错误：无法从 {TOOL_PATH} 导入 ExternalApi。")
    exit(1)

BASE_PATH = "./results_eval_data"
JUDGE_OUTPUT_DIR = "judge"
CONCURRENCY_LIMIT = 5
#
# 最大重试次数
MAX_RETRIES = 5
# 重试基础等待时间(秒)
RETRY_DELAY = 2

success_tokens = ['logicpro_lc2341_0', 'logicpro_lc2392_0', 'logicpro_lc800_0','logicpro_lc2325_0', 'logicpro_lc252_0', 'logicpro_lc267_0', 'logicpro_lc519_0', 'logicpro_lc255_0', 'logicpro_lc101_0', 'logicpro_lc733_0', 'logicpro_lc860_0', 'logicpro_lc1032_0', 'logicpro_lc240_0', 'logicpro_lc263_0', 'logicpro_lc383_0', 'logicpro_lc2034_0', 'logicpro_lc1797_0', 'logicpro_lc640_0', 'logicpro_lc90_0', 'logicpro_lc2512_0', 'logicpro_lc2395_0', 'logicpro_lc2526_0', 'logicpro_lc2443_0', 'logicpro_lc470_0', 'logicpro_lc1197_0', 'logicpro_lc2456_0', 'logicpro_lc1253_0', 'logicpro_lc1958_0', 'logicpro_lc990_0', 'logicpro_lc241_0', 'logicpro_lc2128_0', 'logicpro_lc652_0', 'logicpro_lc51_0', 'logicpro_lc359_0', 'logicpro_lc2490_0', 'logicpro_lc542_0', 'logicpro_lc2005_0', 'logicpro_lc427_0', 'logicpro_lc1038_0', 'logicpro_lc2126_0', 'logicpro_lc1094_0', 'logicpro_lc2225_0', 'logicpro_lc1232_0', 'logicpro_lc2068_0', 'logicpro_lc1812_0', 'logicpro_lc338_0', 'logicpro_lc59_0', 'logicpro_lc1250_0', 'logicpro_lc1659_0', 'logicpro_lc2336_0', 'logicpro_lc78_0', 'logicpro_lc1106_0', 'logicpro_lc49_0', 'logicpro_lc2473_0', 'logicpro_lc2157_0', 'logicpro_lc1803_0', 'logicpro_lc1258_0', 'logicpro_lc292_0', 'logicpro_lc1981_0', 'logicpro_lc2373_0', 'logicpro_lc117_0', 'logicpro_lc1896_0', 'logicpro_lc1605_0', 'logicpro_lc1522_0', 'logicpro_lc1850_0', 'logicpro_lc48_0', 'logicpro_lc36_0', 'logicpro_lc391_0', 'logicpro_lc249_0', 'logicpro_lc1612_0', 'logicpro_lc1632_0', 'logicpro_lc657_0', 'logicpro_lc1329_0', 'logicpro_lc320_0', 'logicpro_lc289_0', 'logicpro_lc401_0', 'logicpro_lc742_0', 'logicpro_lc770_0', 'logicpro_lc806_0', 'logicpro_lc2326_0', 'logicpro_lc1447_0', 'logicpro_lc1134_0', 'logicpro_lc106_0', 'logicpro_lc2572_0', 'logicpro_lc271_0', 'logicpro_lc497_0', 'logicpro_lc2383_0', 'logicpro_lc1956_0', 'logicpro_lc507_0', 'logicpro_lc2430_0', 'logicpro_lc2319_0', 'logicpro_lc1994_0', 'logicpro_lc1942_0', 'logicpro_lc1268_0', 'logicpro_lc480_0', 'logicpro_lc43_0', 'logicpro_lc1861_0', 'logicpro_lc1489_0', 'logicpro_lc716_0', 'logicpro_lc1620_0']
print(len(success_tokens))
success_tokens =set(success_tokens)-set(['logicpro_lc990_0', 'logicpro_lc51_0', 'logicpro_lc359_0', 'logicpro_lc1106_0', 'logicpro_lc770_0'])
success_tokens =list(success_tokens)
# ================= 辅助函数 =================

def get_file_content(path: str) -> Optional[str]:
    if not os.path.exists(path):
        return None
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        print(f"读取异常 {path}: {e}")
        return None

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
    仅用于控制台打印预览，不再用于核心仲裁逻辑。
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

async def call_chat_api(client, messages: List[Dict]) -> str:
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

# ================= 核心处理逻辑 =================

async def process_token(sem, client, token: str) -> Tuple[str, bool, str]:
    async with sem:
        # --- 1. 定位文件路径 ---
        last_underscore = token.rfind('_')
        if last_underscore == -1: return token, False, "Token格式错误"
        folder_name = token[:last_underscore]
        try:
            number = int(token[last_underscore + 1:])
            question_num = number 
        except ValueError: return token, False, "Token数字解析失败"

        target_dir = os.path.join(BASE_PATH, folder_name, "attempt_1", f"question_{question_num}")
        trans_path = os.path.join(target_dir, "translator_output.txt")
        if not os.path.exists(trans_path):
            txts = glob.glob(os.path.join(target_dir, "*.txt"))
            trans_path = txts[0] if txts else None
        if not trans_path: return token, False, "未找到txt输出文件"

        # --- 2. 提取问题与标准答案 ---
        file_content = get_file_content(trans_path)
        if not file_content: return token, False, "文件读取为空"

        split_match = re.search(r'(?i)\n\s*answer\s*:', file_content)
        if not split_match: split_match = re.search(r'(?i)answer\s*:', file_content)
        if not split_match: return token, False, "无法分割问题与答案"

        problem_text = file_content[:split_match.start()].strip()
        gt_answer = file_content[split_match.end():].strip()
        
        # --- 3. 第一轮：模型解题 ---
        messages = []
        solve_prompt = f"""{problem_text} \n
请一步步解决问题，并把最终答案放在最后.
"""
        messages.append({"role": "user", "content": solve_prompt})
        
        ans_content = await call_chat_api(client, messages)
        
        if not ans_content: return token, False, "模型解题步骤 API 调用失败"

        # 这里仅做提取用于控制台显示，不影响后续仲裁逻辑
        model_val = extract_box_content(ans_content)
        print(f"🤖 [{token}] 模型作答完成 (控制台预览提取: {model_val if model_val else 'None/Complex'}) -> 进入仲裁")
        
        # 将第一轮回答加入历史
        messages.append({"role": "assistant", "content": ans_content})

        # --- 4. 准备仲裁所需文件 ---
        code_path = os.path.join(target_dir, "final_corrected_code.py")
        yaml_path = os.path.join(target_dir, "final_corrected_output.yaml")
        if not os.path.exists(yaml_path):
            yamls = glob.glob(os.path.join(target_dir, "*.yaml"))
            if yamls: yaml_path = yamls[0]

        code_text = get_file_content(code_path)
        yaml_text = get_file_content(yaml_path)
        if not code_text or not yaml_text: return token, False, "仲裁失败: 缺少 code 或 yaml 文件"

        # --- 5. 构建仲裁 Prompt (直接注入完整 ans_content) ---
        # 无论 API 是否有记忆，这里都显式提供了所有上下文
        judge_prompt = f"""
以下是造题脚本（包含造题代码和YAML配置,能够被我们的解析函数解析合成大量题目，我们选择出其中一道进行评判）合成的一道问题及对应答案：
【造题代码】：
{code_text}

【YAML配置】：
{yaml_text}

【合成的题目及答案】：
{file_content}

================================================================
【模型对于合成的题目的完整回答（注：模型回答时只传入了题目不传入答案）】：
{ans_content}
================================================================

请仔细阅读上述【模型对于合成的题目的完整回答】，并将其与【合成的题目及答案】进行对比，回答以下问题：
1. 模型给出的答案与合成题目对应的答案是一样的吗？（如果不一样，谁是正确的？）
2. 如果造题脚本给的合成题目对应答案是正确的，然后再请判断该造题脚本是否通过筛选，否则通过为否。

通过判断依据如下：
1：yaml和python脚本生成的问题题面和答案一定要清晰合理，包含解题所需的必要信息。题面文本必须包含对答案格式的说明并给出一致格式的示例(因为我们之后会使用 if <做题者答案>==<造题框架给出的标准答案>： 来判断做题者答案正确性，会对答案格式要求较严苛，尽量以数值，对象名称，python字典，列表，固定格式字符串等易评估的形式输出每个小问的答案，不要有自然语言等其他不好等价评估的答案格式），多个小问请分别放置在queries字段的q1,q2,...,qn里，万一你放在一起，不同小问答案请用====拼接。小问数量不要超过3个。
2：输出的题干文本中严禁出现题目的生成逻辑，唯一性验证，解题思路提示等与玩家解题无关的信息（answer: 除外），这些信息体现在造题逻辑中即可（要区别1:题目条件与约束：渲染给玩家的、需要推理的约束条件与2:唯一解保证验证模块：内部使用的，不暴露、确保题目有唯一解的手段，但是如果为了达成唯一解而新增了一些约束，这些约束应该暴露在最终题目文本中。）
3：yaml和python造题代码执行结果必须与题面规则的自然语言描述保持一致。不能“对机器作弊”，因为脚本内部拥有完整信息能跑通，而根据其输出文本解题的人类（或AI）完全由于信息缺失而无法求解。
务必严格按照下述格式输出：
#output begin  
答案一致：<是/否，如果否，请分析谁是正确的并给出原因>  
正确答案来自：<造题脚本/模型/两者均错误/两者均正确>
通过：<是/否>  
评判原因：<原因>  
#output end 
"""
        messages.append({"role": "user", "content": judge_prompt})

        # --- 6. 调用仲裁 ---
        judge_resp = await call_chat_api(client, messages)
        
        if judge_resp:
            try:
                output_filename = os.path.join(JUDGE_OUTPUT_DIR, f"{token}.txt")
                # 保存完整日志：模型回答 + 分隔线 + 仲裁结果
                full_log_content = f"{ans_content}\n\n-------------------------\n\n{judge_resp}"
                with open(output_filename, "w", encoding="utf-8") as f:
                    f.write(full_log_content)
            except Exception as e:
                print(f"❌ [{token}] 保存仲裁文件失败: {e}")

            if extract_verdict(judge_resp):
                print(f"✅ [{token}] 仲裁通过")
                return token, True, "Judge Passed"
            else:
                print(f"❌ [{token}] 仲裁不通过")
                return token, False, "Judge Failed"
        else:
            return token, False, "仲裁步骤 API 调用失败"

# ================= 主程序 =================

async def main():
    if not os.path.exists(BASE_PATH):
        print(f"错误：基础路径不存在: {BASE_PATH}")
        return

    os.makedirs(JUDGE_OUTPUT_DIR, exist_ok=True)
    print(f"仲裁结果将保存至: {os.path.abspath(JUDGE_OUTPUT_DIR)}")

    print("正在初始化 DEEPSEEKClient...")
    client = DEEPSEEKClient(app_id="5cafd46a3b2342b5a903afafc38d4aef", app_secret="iv+JZxHTQKrpYmxx1U9HNyXEjJNZcUhlBCkmT/lSYIE=") #app_id="5cafd46a3b2342b5a903afafc38d4aef", app_secret="iv+JZxHTQKrpYmxx1U9HNyXEjJNZcUhlBCkmT/lSYIE="
    
    # 使用 try-finally 确保 Client 关闭
    try:
        sem = asyncio.Semaphore(CONCURRENCY_LIMIT)
        
        tasks = []
        print(f"开始处理 {len(success_tokens)} 个任务 (全部进行仲裁)...")
        
        for token in success_tokens:
            tasks.append(asyncio.create_task(process_token(sem, client, token)))
            
        results = await asyncio.gather(*tasks)
        
        judge_pass_list = []
        judge_fail_list = []
        error_list = []

        for token, is_pass, msg in results:
            if msg == "Judge Passed":
                judge_pass_list.append(token)
            elif msg == "Judge Failed":
                judge_fail_list.append(token)
            else:
                error_list.append(f"{token}: {msg}")
                
        print("\n" + "="*60)
        print(f"最终结果统计 (Total: {len(success_tokens)})")
        print("="*60)
        print(f"仲裁通过数量: {len(judge_pass_list)}")
        print(f"仲裁失败数量: {len(judge_fail_list)}")
        print(f"程序/数据异常: {len(error_list)}")
        
        print("-" * 60)
        print("【通过仲裁的元素列表 (Arbitration Passed)】:")
        print(judge_pass_list)
        
        print("-" * 60)
        print("【未通过仲裁的元素列表 (Arbitration Failed)】:")
        print(judge_fail_list)
        
        if error_list:
            print("-" * 60)
            print("【异常详情】:")
            for d in error_list:
                print(d)
        print("="*60)

    finally:
        # 关闭连接资源，消除 aiohttp 报错
        print("正在关闭客户端连接...")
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
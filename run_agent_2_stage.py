import os
import requests
import re
import yaml
import subprocess
import time
import json
import sys
import asyncio
import argparse
import tempfile
from typing import Dict, Any, List, Optional, TypedDict
from langgraph.graph import StateGraph, END

# 请确保路径正确
Path = "模型API调用脚本路径（你可以修改为你自己的调用方式）"
sys.path.append(Path)
try:
    from ExternalApi import DEEPSEEKClient, GPT5Client, GPTO3, GPT4OClient
except ImportError:
    print("Warning: ExternalApi module not found. Model client may not work.")
    DEEPSEEKClient = GPT5Client = GPTO3 = GPT4OClient = None

# 定义状态类型
class WorkflowState(TypedDict):
    # 输入参数
    n: int  # 这里 n 现在代表"目标成功的拓展题数量"
    original_question: str
    question_name: str
    generate_questions: bool
    model_eval_final: bool
    data_augment: bool
    workspace: str
    output_folder: str
    model_name: str
    
    # 计数与目标
    original_success_count: int     # 原题成功计数
    expanded_success_count: int     # 拓展题成功计数
    target_expanded_success: int    # 目标拓展题成功数
    
    # 处理状态
    current_stage: str
    attempt_count: int
    total_attempt: int
    max_attempts: int
    debug_times: int
    need_data_augment: bool
    has_saved_before_success: bool
    
    # 数据存储
    generated_questions: List[str]
    question_names: List[str]
    question_types: List[str]       # 标记题目类型: 'original' 或 'expanded'
    prepared_stages: List[str]
    current_question_index: int
    current_yaml_content: Optional[str]
    current_python_code: Optional[str]
    translator_output: Optional[str]
    error_info: Optional[str]
    success_list: List[str]
    
    # 成功前的状态存储
    before_success_yaml: Optional[str]
    before_success_python: Optional[str]
    before_success_error: Optional[str]
    debug_analysis: Optional[str]
    
    # 输出路径
    base_output_folder: str
    current_attempt_folder: str
    current_question_folder: str
    
    # 模型客户端
    model_client: Any
    conversation_history: List[Dict[str, str]]
    reusable_stage_content: Optional[str]
    
    final_stage_content_list: List[str]
    
class MathProblemWorkflow:
    def __init__(self):
        self.graph = self._build_graph()
    
    def _build_graph(self):
        """构建工作流图"""
        workflow = StateGraph(WorkflowState)
        
        # 添加节点
        workflow.add_node("initialize", self.initialize)
        workflow.add_node("generate_questions", self.generate_questions)
        workflow.add_node("prepare_stages", self.prepare_stages)
        workflow.add_node("setup_question", self.setup_question)
        workflow.add_node("extract_yaml_code", self.extract_yaml_code)
        workflow.add_node("test_yaml", self.test_yaml)
        workflow.add_node("debug_yaml", self.debug_yaml)
        workflow.add_node("check_data_augment", self.check_data_augment)
        workflow.add_node("data_augmentation", self.data_augmentation)
        workflow.add_node("evaluate_problem", self.evaluate_problem)
        workflow.add_node("finalize", self.finalize)
        
        # 设置入口点
        workflow.set_entry_point("initialize")
        
        # 添加条件边
        workflow.add_conditional_edges(
            "initialize",
            self.should_generate_questions,
            {
                "generate": "generate_questions",
                "skip": "prepare_stages" # 如果不生成拓展题，只处理原题
            }
        )
        
        workflow.add_edge("generate_questions", "prepare_stages")
        workflow.add_edge("prepare_stages", "setup_question")
        
        # Setup question 会自行判断是否跳过某些题目，如果所有题目都处理完（或跳过完），返回 done
        workflow.add_conditional_edges(
            "setup_question",
            self.has_more_questions,
            {
                "continue": "extract_yaml_code",
                "done": "finalize"
            }
        )
        
        workflow.add_edge("extract_yaml_code", "test_yaml")
        
        workflow.add_conditional_edges(
            "test_yaml",
            self.test_result_condition,
            {
                "success": "check_data_augment",
                "debug": "debug_yaml",
                "fail": "setup_question"
            }
        )
        
        workflow.add_conditional_edges(
            "debug_yaml",
            self.debug_condition,
            {
                "retry": "test_yaml",
                "fail": "setup_question"
            }
        )
        
        workflow.add_conditional_edges(
            "check_data_augment",
            self.augmentation_condition,
            {
                "augment": "data_augmentation",
                "skip": "evaluate_problem"
            }
        )
        
        workflow.add_edge("data_augmentation", "test_yaml")
        
        workflow.add_conditional_edges(
            "evaluate_problem",
            self.evaluation_condition,
            {
                "success": "setup_question",
                "retry": "extract_yaml_code",
                "skip": "setup_question",
                "fail": "setup_question"
            }
        )
        
        workflow.add_edge("finalize", END)
        
        return workflow.compile()
    
    # --- 条件判断函数 ---
    async def _call_model(self, state, messages):
        """统一模型调用接口 - 增加简单的内部重试"""
        max_retries = 5
        for i in range(max_retries):
            try:
                if state["model_client"] is not None:
                    response = await state["model_client"].text2text(messages)
                    content = response['content'] if isinstance(response, dict) and 'content' in response else str(response)
                    return content
                else:
                    messages['generation_params'] = {'max_new_tokens': 32768}
                    #messages['chat_template_kwargs'] = {'reasoning_effort': 'high'}
                    response = requests.post('http://10.244.124.209:6667/model', json=messages).json()['output']
                    content = response['content'] if isinstance(response, dict) and 'content' in response else str(response)
                    return content
            except Exception as e:
                print(f"API Call failed (Attempt {i+1}/{max_retries}): {e}")
                if i == max_retries - 1:
                    # 最后一次尝试失败，抛出异常或返回错误信息
                    # 返回错误信息字符串，以便外层 extract_code 能捕获到非空字符串但提取失败
                    return f"API Error: {str(e)}"
                await asyncio.sleep(2) # 简易 backoff
        print("调用模型失败！！！！！！！！！！！")
        return ""
    def should_generate_questions(self, state: WorkflowState) -> str:
        if state["generate_questions"] and state["original_question"]:
            return "generate"
        return "skip"
    
    def has_more_questions(self, state: WorkflowState) -> str:
        # setup_question 已经负责了索引推进和跳过逻辑
        # 只要当前索引还在范围内，就继续
        if state["current_question_index"] < len(state["prepared_stages"]):
            return "continue"
        return "done"
    
    def test_result_condition(self, state: WorkflowState) -> str:
        if state.get("error_info") is None and state.get("translator_output"):
            return "success"
        elif state["attempt_count"] < state["max_attempts"]:
            return "debug"
        return "fail"

    def debug_condition(self, state: WorkflowState) -> str:
        if state["current_yaml_content"] and state["attempt_count"] < state["max_attempts"]:
            return "retry"
        return "fail"
    
    def augmentation_condition(self, state: WorkflowState) -> str:
        if state["data_augment"] and state["need_data_augment"]:
            return "augment"
        return "skip"
    
    def evaluation_condition(self, state: WorkflowState) -> str:
            if not state["model_eval_final"]:
                return "skip"
            
            if state.get("error_info") and "评估不通过" in state["error_info"]:
                if state["attempt_count"] < state["max_attempts"]:
                    return "retry"
                else:
                    return "fail"

            if state.get("error_info") is None:
                return "success"
            
            return "retry"
    
    # --- 节点函数 ---
    
    async def initialize(self, state: WorkflowState) -> WorkflowState:
        """初始化工作流"""
        print(f"\n{'='*60}")
        print(f"开始第 {state['total_attempt']} 次总尝试")
        print(f"目标: 原题成功1次即止，拓展题成功 {state['n']} 次即止")
        print(f"{'='*60}")
        
        attempt_folder = os.path.join(state["base_output_folder"], f"attempt_{state['total_attempt']}")
        os.makedirs(attempt_folder, exist_ok=True)
        
        # 初始化模型客户端
        # 注意：请根据实际情况配置 Key
        model_client = None#DEEPSEEKClient(app_id="85ecfac0b1ed45d6883958efc0a04125", app_secret="l/2QEQvjxxsNWzygwd3xH4lti59SgvblpXwVEnMap+4=")#app_id="85ecfac0b1ed45d6883958efc0a04125", app_secret="l/2QEQvjxxsNWzygwd3xH4lti59SgvblpXwVEnMap+4=")
        #DEEPSEEKClient()
        return {
            **state,
            "current_attempt_folder": attempt_folder,
            "model_client": model_client,
            "conversation_history": [],
            "generated_questions": [],
            "question_names": [],
            "question_types": [],
            "prepared_stages": [],
            "current_question_index": 0,
            "attempt_count": 0,
            "debug_times": 0,
            "success_list": [],
            "original_success_count": 0,
            "expanded_success_count": 0,
            "target_expanded_success": state['n'], # 将输入的n作为拓展题的目标成功数
            "need_data_augment": True,
            "has_saved_before_success": False,
            "before_success_yaml": None,
            "before_success_python": None,
            "before_success_error": None,
            "debug_analysis": None,
            "reusable_stage_content": None,
            "final_stage_content_list": []
        }
    
    async def generate_questions(self, state: WorkflowState) -> WorkflowState:
            """生成相关问题 - 固定生成20道拓展题"""
            fixed_generate_count = 20  # 固定生成20道
            print(f"\n=== 开始生成 {fixed_generate_count} 个相关数学问题 ===")
            
            # 构建问题列表：5个原题 + 生成的拓展题
            # 初始放入5个原题
            final_questions_list = [state["original_question"]] #* 5
            final_types_list = ["original"] #* 5
            
            generated_expanded_questions = []
            
            # 准备 Prompt
            if state["model_client"] is not None:
                input_content = {'messages': []}
            else:
                input_content = {'prompt': {'messages': []}}
            
            stage_prompts = [
                # Stage 1: 生成拓展题
                f"{state['original_question']}\n基于上述题目生成{fixed_generate_count}道更具深度和综合性的拓展题，务必改变题目的情境，场景，数据及考点，引入新的变量或条件，提升问题的复杂度和挑战性。",
                # Stage 2: 格式化输出
                f"把上述{fixed_generate_count}道拓展题以下述格式输出。\n# question n begin\n<生成的question n>\n# question n end"
            ]
            
            for i, prompt_content in enumerate(stage_prompts, 1):
                message = {"role": "user", "content": prompt_content}
                
                if state["model_client"] is not None:
                    input_content['messages'].append(message)
                else:
                    input_content['prompt']['messages'].append(message)
                
                try:
                    response_content = await self._call_model(state, input_content)
                    if state["model_client"] is not None:
                        input_content['messages'].append({"role": "assistant", "content": response_content})
                    else:
                        input_content['prompt']['messages'].append({"role": "assistant", "content": response_content})
                    
                    print(f"Generate Questions Stage {i} 处理完成")
                except Exception as e:
                    print(f"Generate Questions Stage {i} 处理失败: {str(e)}")
                    # 失败则只返回原题列表
                    return {
                         **state,
                        "generated_questions": final_questions_list,
                        "question_types": final_types_list
                    }
            
            # 提取生成的问题
            if state["model_client"] is not None:
                last_response = input_content['messages'][-1]['content']
            else:
                last_response = input_content['prompt']['messages'][-1]['content']
            
            for i in range(1, fixed_generate_count + 1):
                question_content = self.extract_question_content(last_response, i)
                if question_content:
                    generated_expanded_questions.append(question_content)
                else:
                    print(f"警告: 未能提取到第 {i} 个拓展问题")
            
            # 组合最终列表
            final_questions_list.extend(generated_expanded_questions)
            final_types_list.extend(["expanded"] * len(generated_expanded_questions))
            
            # 保存
            question_folder = os.path.join(state["current_attempt_folder"], "generated_questions")
            os.makedirs(question_folder, exist_ok=True)
            for i, question in enumerate(generated_expanded_questions):
                with open(os.path.join(question_folder, f"expanded_question_{i}.txt"), 'w', encoding='utf-8') as f:
                    f.write(question)
            
            return {
                **state,
                "generated_questions": final_questions_list,
                "question_types": final_types_list
            }
    
    async def prepare_stages(self, state: WorkflowState) -> WorkflowState:
        """准备Stage文件"""
        # 如果没有生成问题（跳过了generate_questions），则手动构建5个原题
        if not state["generated_questions"]:
             questions = [state["original_question"]] #* 5
             types = ["original"] #* 5
        else:
             questions = state["generated_questions"]
             types = state["question_types"]

        print(f"\n=== 准备Stage文件，共 {len(questions)} 个任务 ===")
        
        stage_folder_path = os.path.join(state["workspace"], 'prompts/Stage/')
        prepared_stages = []
        question_names = []
        final_stage_content_list = []
        stage_file_path = os.path.join(stage_folder_path, "stage_1.md")
        stage_content = ""
        if os.path.exists(stage_file_path):
            with open(stage_file_path, 'r', encoding='utf-8') as f:
                stage_content = f.read()
        debug_stage_file_path = "./prompts/Stage/debug_data.md"
        debug_stage_content = ""
        if os.path.exists(debug_stage_file_path):
            with open(debug_stage_file_path, 'r', encoding='utf-8') as f:
                debug_stage_content = f.read()
        for i, question in enumerate(questions):
            # 区分命名: 原题用 original_i, 拓展题用 expanded_i (或者统一序号)
            q_type = types[i]
            q_name = f"{state['question_name']}_{i}"
            
            stage_content_with_question = stage_content.replace('<question_name>', q_name)
            debug_stage_content_with_question = debug_stage_content.replace('<question_name>', q_name)
#             注意事项：
# 1：yaml和python脚本生成的问题题面和答案一定要清晰合理，包含解题所需的必要信息。题面文本必须包含对答案格式的说明并给出一致格式的示例(因为我们之后会使用 if <做题者答案>==<造题框架给出的标准答案>： 来判断做题者答案正确性，会对答案格式要求较严苛，尽量以数值，对象名称，python字典，列表，固定格式字符串等易评估的形式输出每个小问的答案，不要有自然语言等其他不好等价评估的答案格式），不同小问的答案用====连接。
# 2：确保解题过程需要结合多条规则进行多步推演。在这个过程中要区分“题目环境”与“显见线索”：“题目环境”包含解题必备的信息；而“显见线索”则除解题必备信息外，让玩家“无需思考即可直接填空”的线索，要避免“显见线索”的出现。
# 3：输出的题干文本中严禁出现题目的生成逻辑，唯一性验证，解题思路提示等与玩家解题无关的信息（answer: 除外），这些信息体现在造题逻辑中即可（要区别1:题目条件与约束：渲染给玩家的、需要推理的约束条件与2:唯一解保证验证模块：内部使用的，不暴露、确保题目有唯一解的手段，但是如果为了达成唯一解而新增了一些约束，这些约束应该暴露在最终题目文本中。）
# 4：造题框架仍需保持能生成200+不同题目的能力，以及造题逻辑保留唯一解验证模块。
# 5：yaml和python造题代码执行结果必须与题面规则的自然语言描述保持一致。不能“对机器作弊”，因为脚本内部拥有完整信息能跑通，而根据其输出文本解题的人类（或AI）完全由于信息缺失而无法求解。
            #{
            final_stage_content = f"""{stage_content_with_question}
你需要针对下述数学题生成yaml和python造题框架:

## question begin
{question} 
## question end
请务必严格按以下格式输出：\n## yaml begin\n<yaml>\n## yaml end\n## python begin\n<python>\n## python end\n"""
            prepared_stages.append(final_stage_content)
            question_names.append(q_name)
            final_stage_content_list.append(debug_stage_content_with_question)
        return {
            **state,
            "prepared_stages": prepared_stages,
            "question_names": question_names,
            "question_types": types, # 确保types被更新
            "final_stage_content_list": final_stage_content_list
        }
    
    async def setup_question(self, state: WorkflowState) -> WorkflowState:
        """设置当前问题环境 - 包含智能跳过逻辑"""
        
        # 1. 检查是否是从失败路径回来的重试
        is_failure_retry = state.get("attempt_count", 0) >= state.get("max_attempts", 20)
        
        current_idx = state["current_question_index"]
        
        # 如果是重试失败，先推进索引
        if is_failure_retry:
            current_idx += 1

        # 2. 智能跳过逻辑：循环检查当前题目是否需要处理
        while current_idx < len(state["prepared_stages"]):
            q_type = state["question_types"][current_idx]
            
            # 条件A: 原题，且原题已经成功过至少1次 -> 跳过
            if q_type == "original" and state["original_success_count"] >= 1:
                print(f"跳过索引 {current_idx} ({q_type}): 原题已达成成功目标。")
                current_idx += 1
                continue
            
            # 条件B: 拓展题，且拓展题成功数已达标 -> 跳过
            if q_type == "expanded" and state["expanded_success_count"] >= state["target_expanded_success"]:
                print(f"跳过索引 {current_idx} ({q_type}): 拓展题已达成目标 ({state['expanded_success_count']}/{state['target_expanded_success']})。")
                current_idx += 1
                continue
            
            # 如果不需要跳过，则跳出循环，开始处理该题
            break
            
        # 3. 更新索引回状态
        # 如果索引越界，说明处理完毕
        if current_idx >= len(state["prepared_stages"]):
            return {
                **state,
                "current_question_index": current_idx # 这会导致 has_more_questions 返回 done
            }
            
        # 4. 正常设置新题目环境
        question_idx_display = current_idx + 1
        q_name = state["question_names"][current_idx]
        q_type = state["question_types"][current_idx]
        
        print(f"\n{'='*50}")
        print(f"处理第 {question_idx_display}/{len(state['prepared_stages'])} 题")
        print(f"名称: {q_name} | 类型: {q_type}")
        print(f"当前进度 -> 原题成功: {state['original_success_count']}/1 | 拓展题成功: {state['expanded_success_count']}/{state['target_expanded_success']}")
        print(f"{'='*50}")
        
        question_folder = os.path.join(state["current_attempt_folder"], f"question_{current_idx}")
        os.makedirs(question_folder, exist_ok=True)
        
        is_new_question = (
            "current_question_folder" not in state or 
            state["current_question_folder"] != question_folder or 
            state["current_question_index"] != current_idx # 确保索引变化也重置
        )
        
        return {
            **state,
            "current_question_index": current_idx, # 更新为跳过后的索引
            "current_question_folder": question_folder,
            "attempt_count": 0 if is_new_question else state["attempt_count"],
            "has_saved_before_success": False if is_new_question else state.get("has_saved_before_success", False),
            "need_data_augment": True,
            "error_info": None,
            "translator_output": None,
            "before_success_yaml": None,
            "before_success_python": None,
            "before_success_error": None,
            "debug_analysis": None,
            "reusable_stage_content": state["final_stage_content_list"][current_idx]
        }

    async def extract_yaml_code(self, state: WorkflowState) -> WorkflowState:
        """提取YAML和Python代码"""
        is_eval_retry = state.get("error_info") and "评估不通过" in state["error_info"]

        if not is_eval_retry:
            prepared_stage = state["prepared_stages"][state["current_question_index"]]
            msg = [{"role": "user", "content": prepared_stage}]
            
            if state["model_client"] is not None:
                input_content = {'messages': msg}
            else:
                input_content = {'prompt': {'messages': msg}}
            # === 添加内部重试循环 ===
            max_extract_retries = 10  # 最多重试3次提取
            extract_attempt = 0
            yaml_content = None
            while extract_attempt < max_extract_retries and yaml_content is None:
                try:
                    extract_attempt += 1
                    print(f"YAML提取尝试 {extract_attempt}/{max_extract_retries}")
                    response_content = await self._call_model(state, input_content)
                    yaml_content, python_code = self.extract_yaml_and_code(response_content)
                    print(response_content)
                    if not yaml_content:
                        print("未提取到yaml")
                        # return {
                        #     **state,
                        #     "error_info": None,
                        #     "translator_output": None
                        # }
                    else:
                        return {
                            **state,
                            "current_yaml_content": yaml_content,
                            "current_python_code": python_code,
                            "error_info": None,
                            "translator_output": None
                        }
                        
                except Exception as e:
                    print(f"问题处理失败: {str(e)}")
                    # 失败时不增加索引，依靠 setup_question 的重试/跳过逻辑处理
                    # 但这里我们需要设置 error_info 以便流程控制
                    return {
                        **state,
                        "error_info": f"模型调用失败: {str(e)}"
                        # 注意：如果模型直接挂了，test_yaml会检测到没内容报错，然后进入重试
                    }
            if not yaml_content:
                print("最终仍未提取到yaml")
                return {
                    **state,
                    "error_info": None,
                    "translator_output": None
                }
        else:
            return {
                **state,
                "error_info": None,
                "translator_output": None
            }
            
    async def test_yaml(self, state: WorkflowState) -> WorkflowState:
        """测试YAML文件"""
        if not state["current_yaml_content"]:
            return {**state, "error_info": "没有YAML内容可测试"}
        
        current_q_name = state["question_names"][state["current_question_index"]]
        
        success, error_info, translator_output = self.save_yaml_and_code(
            state["current_yaml_content"],
            state["current_python_code"],
            state["attempt_count"] + 1,
            state["current_question_folder"],
            current_q_name,
            state["workspace"]
        )
        
        state_updates = {
            "attempt_count": state["attempt_count"] + 1,
            "error_info": error_info,
            "translator_output": translator_output,
        }
        
        if success:
            print(f"运行成功")
            self._save_final_files(state, translator_output)
            
            # 保存成功前状态
            if not state.get("has_saved_before_success", False):
                if state.get("before_success_yaml") or state.get("before_success_error"):
                    self.save_before_success_state(state)
                    state_updates["has_saved_before_success"] = True

            # 如果不开启模型评估，YAML测试成功就算成功
            if not state["model_eval_final"]:
                if current_q_name not in state["success_list"]:
                    state_updates["success_list"] = state["success_list"] + [current_q_name]
                    state_updates["debug_times"] = state["debug_times"] + state["attempt_count"]
                    
                    # === 更新类别计数 ===
                    q_type = state["question_types"][state["current_question_index"]]
                    if q_type == "original":
                        state_updates["original_success_count"] = state["original_success_count"] + 1
                        print(f"✅ 原题 '{current_q_name}' 成功！")
                    else:
                        state_updates["expanded_success_count"] = state["expanded_success_count"] + 1
                        print(f"✅ 拓展题 '{current_q_name}' 成功！")
        
        return {**state, **state_updates}

    def _save_final_files(self, state, translator_output):
        """辅助函数：保存最终文件"""
        folder = state["current_question_folder"]
        with open(os.path.join(folder, "final_corrected_output.yaml"), 'w', encoding='utf-8') as f:
            f.write(state["current_yaml_content"])
        if state["current_python_code"]:
            with open(os.path.join(folder, "final_corrected_code.py"), 'w', encoding='utf-8') as f:
                f.write(state["current_python_code"])
        if translator_output:
            with open(os.path.join(folder, "translator_output.txt"), 'w', encoding='utf-8') as f:
                f.write(translator_output)

    async def debug_yaml(self, state: WorkflowState) -> WorkflowState:
        """调试YAML文件 - 保持原逻辑"""
        if not state["error_info"]:
            return state
        
        print(f"问题调试 - 错误信息: {state['error_info']}") # 打印简略信息
        
        before_success_state = {}
        if not state.get("has_saved_before_success", False):
            before_success_state = {
                "before_success_yaml": state["current_yaml_content"],
                "before_success_python": state["current_python_code"],
                "before_success_error": state["error_info"],
            }
        
        current_yaml = state["current_yaml_content"] or ""
        current_python = state["current_python_code"] or ""
        syntax_doc = state.get("reusable_stage_content", "")

        correction_content = f"""{syntax_doc}
## Error information begin
{state['error_info']}
## Error information end
## Error yaml begin
{current_yaml}
## Error yaml end
## Error python begin
{current_python}
## Error python end
注意事项(务必遵守)：
1：yaml和python脚本生成的问题题面和答案一定要清晰合理，包含解题所需的必要信息。题面文本必须包含对答案格式的说明并给出一致格式的示例(因为我们之后会使用 if <做题者答案>==<造题框架给出的标准答案>： 来判断做题者答案正确性，会对答案格式要求较严苛，尽量以数值，对象名称，python字典，列表，固定格式字符串等易评估的形式输出每个小问的答案，不要有自然语言等其他不好等价评估的答案格式），多个小问请分别放置在queries字段的q1,q2,...,qn里，万一你放在一起，不同小问答案请用====拼接。小问数量不要超过3个。
2：确保解题过程需要结合多条规则进行多步推演。在这个过程中要区分“题目环境”与“显见线索”：“题目环境”包含解题必备的信息；而“显见线索”则除解题必备信息外，让玩家“无需思考即可直接填空”的线索，要避免“显见线索”的出现。
3：输出的题干文本中严禁出现题目的生成逻辑，唯一性验证，解题思路提示等与玩家解题无关的信息（answer: 除外），这些信息体现在造题逻辑中即可（要区别1:题目条件与约束：渲染给玩家的、需要推理的约束条件与2:唯一解保证验证模块：内部使用的，不暴露、确保题目有唯一解的手段，但是如果为了达成唯一解而新增了一些约束，这些约束应该暴露在最终题目文本中。）
4：造题框架仍需保持能生成200+不同题目的能力（例如输入随机化），以及造题逻辑保留唯一解验证模块。
5：yaml和python造题代码执行结果必须与题面规则的自然语言描述保持一致。不能“对机器作弊”，因为脚本内部拥有完整信息能跑通，而根据其输出文本解题的人类（或AI）完全由于信息缺失而无法求解。
请务必严格按以下格式输出debug后的yaml与python代码。
## yaml begin\n<yaml>\n## yaml end\n## python begin\n<python>\n## python end\n
"""

        try:
            # 统一调用逻辑
            msg = [{"role": "user", "content": correction_content}]
            if state["model_client"] is not None:
                response_content = await self._call_model(state,{'messages': msg})
            else:
                response_content = await self._call_model(state,{'prompt': {'messages': msg}})
            print(response_content)    
            debug_analysis = self.extract_debug_analysis(response_content)
            yaml_content, python_code = self.extract_yaml_and_code(response_content)
            if not yaml_content:
                return {
                    **state,
                    **before_success_state,
                    "debug_analysis": debug_analysis,
                    "error_info": None
                }
            else:
                return {
                    **state,
                    **before_success_state,
                    "debug_analysis": debug_analysis,
                    "current_yaml_content": yaml_content,
                    "current_python_code": python_code,
                    "error_info": None
                }
        except Exception as e:
            return {**state, "error_info": f"调试请求失败: {str(e)}"}

    async def check_data_augment(self, state: WorkflowState) -> WorkflowState:
        """检查数据增强"""
        if state["data_augment"] and state["need_data_augment"]:
            print(f"=== 检查数据增强: 需要执行 ===")
            return state
        print(f"=== 检查数据增强: 跳过 ===")
        return state

    async def data_augmentation(self, state: WorkflowState) -> WorkflowState:
        """数据增强 - 保持原逻辑"""
        print(f"\n=== 开始数据增强阶段 ===")
        current_yaml = state["current_yaml_content"] or ""
        current_python = state["current_python_code"] or ""
        syntax_doc = state.get("reusable_stage_content", "")
    
        # 为了保证功能完整，这里使用简化的迭代逻辑，实际部署时请把原代码的augmentation_steps列表粘回
        # 此处我假设您会保留原有的 Prompt 文本
    
        # 重新构建 steps 列表，引用原代码文本（在实际合并时请替换）
        steps_prompts = [
            """现在开始第一阶段泛化拓展：\n语法文档：{}\n当前Python代码：{}\n当前YAML内容：{}
            请对YAML和Python脚本进行重构，目标是建立一个可生成至少200道题目的造题框架。请严格区分两者职责并执行以下操作：
             判断生成模式：正向生成：（先随机产生输入 -> 再通过完备的解题逻辑得到输出答案），逆向生成：（先随机产生输出答案 -> 完备地验证答案正确性/反推约束条件 -> 构造输入），请选择最合适的生成方式。
             原子参数全量泛化：拒绝硬编码，用随机取值的变量代指，并在其他逻辑中通过指针引用这些变量，而非固定数值或实体。可以根据生成模式随机产生输入或输出，以及中间变量。
            目标：输出一个参数化程度极高的 YAML 框架和必要的 Python 辅助代码，确保每次解析运行该框架都能生成数值和实体不同的题目。
            注意事项：
            1:题面文本必须包含对答案格式的说明并给出一致格式的示例(因为我们之后会使用 if <做题者答案>==<造题框架给出的标准答案>： 来判断做题者答案正确性，会对答案格式要求较严苛，尽量以数值，对象名称，python字典，列表，固定格式字符串等易评估的形式输出每个小问的答案，不要有自然语言等其他不好等价评估的答案格式）。
            2：确保解题过程需要结合多条规则进行多步推演。在这个过程中要区分“题目环境”与“显见线索”：“题目环境”包含解题必备的信息；而“显见线索”则除解题必备信息外，让玩家“无需思考即可直接填空”的线索，要避免“显见线索”的出现。
            3：输出的题干文本中严禁出现题目的生成逻辑，唯一性验证，解题思路提示等与玩家解题无关的信息（answer: 除外），这些信息体现在造题逻辑中即可（要区别1:题目条件与约束：渲染给玩家的、需要推理的约束条件与2:唯一解保证验证模块：内部使用的，不暴露、确保题目有唯一解的手段，但是如果为了达成唯一解而新增了一些约束，这些约束应该暴露在最终题目文本中。）
            4：造题框架仍需保持能生成200+不同题目的能力，以及造题逻辑保留唯一解验证模块。
            5：yaml和python造题代码执行结果必须与题面规则的自然语言描述保持一致。不能“对机器作弊”，因为脚本内部拥有完整信息能跑通，而根据其输出文本解题的人类（或AI）完全由于信息缺失而无法求解。
            请输出拓展方案，拓展后完整的python文件和拓展后完整的yaml文件，务必严格按以下格式输出：
            #### Expansion plan and specific parts
            <拓展方案及具体部分>
            #### Expansion plan and specific parts
            #### final code begin
            <拓展后完整的python文件>
            #### final code end
            #### final yaml begin
            <拓展后完整的yaml文件>
            #### final yaml end
            """,
            
            """再进一步泛化拓展：\n语法文档：{}\n当前Python代码：{}\n当前YAML内容：{}
            如果合适，在此阶段打破"固定条件规则"的限制，通过类比和抽象，改进YAML和Python脚本使题目内部的条件规则也可以随机生成。
            目标：生成题目时，其内部的逻辑关系符号、条件数量、约束限制，相对关系，描述句式，规则等均抽象为变量，将同类逻辑操作进行合并，其本身内容及数量可随机变化，从而大幅提升题目生成的多样性和覆盖范围。
            注意：题目文本要通俗易懂，逻辑清晰，一些不常见的规则或定义需在题目中进行解释，不要添加对解题毫无帮助的“干扰约束”与规则定义。
            注意事项：
            1:题面文本必须包含对答案格式的说明并给出一致格式的示例(因为我们之后会使用 if <做题者答案>==<造题框架给出的标准答案>： 来判断做题者答案正确性，会对答案格式要求较严苛，尽量以数值，对象名称，python字典，列表，固定格式字符串等易评估的形式输出每个小问的答案，不要有自然语言等其他不好等价评估的答案格式）。
            2：确保解题过程需要结合多条规则进行多步推演。在这个过程中要区分“题目环境”与“显见线索”：“题目环境”包含解题必备的信息；而“显见线索”则除解题必备信息外，让玩家“无需思考即可直接填空”的线索，要避免“显见线索”的出现。
            3：输出的题干文本中严禁出现题目的生成逻辑，唯一性验证，解题思路提示等与玩家解题无关的信息（answer: 除外），这些信息体现在造题逻辑中即可（要区别1:题目条件与约束：渲染给玩家的、需要推理的约束条件与2:唯一解保证验证模块：内部使用的，不暴露、确保题目有唯一解的手段，但是如果为了达成唯一解而新增了一些约束，这些约束应该暴露在最终题目文本中。）
            4：造题框架仍需保持能生成200+不同题目的能力，以及造题逻辑保留唯一解验证模块。
            5：yaml和python造题代码执行结果必须与题面规则的自然语言描述保持一致。不能“对机器作弊”，因为脚本内部拥有完整信息能跑通，而根据其输出文本解题的人类（或AI）完全由于信息缺失而无法求解。
            请输出拓展方案，拓展后完整的python文件和拓展后完整的yaml文件，务必严格按以下格式输出：
            #### Expansion plan and specific parts
            <拓展方案及具体部分>
            #### Expansion plan and specific parts
            #### final code begin
            <拓展后完整的python文件>
            #### final code end
            #### final yaml begin
            <拓展后完整的yaml文件>
            #### final yaml end
            """,
            
           """再进一步泛化拓展：\n语法文档：{}\n当前Python代码：{}\n当前YAML内容：{}
            如果合适，在此阶段进一步改进YAML和Python脚本，通过函数，逻辑，关系，条件，挥着等的复合与叠加及引入辅助变量，进一步提升逻辑的复杂度和隐蔽性，确保生成的题目具有高阶推理价值。
            目标：通过函数复合、引入隐式辅助变量及混合多元约束，将简单逻辑关系升级为多层次、高隐蔽性的复合推理结构。显著提升其逻辑深度，实现高质量、高复杂度的题目泛化生成。
            同时务必新增唯一解验证模块，并保证验证过程高效（搜索时间限制在3分钟内）。
            注意，最终版本的 YAML 和 Python 代码至少要能够生成200道不同的题目，且生成的题目文本中应包含对应生成答案的格式说明，以便用户按照该格式写答案，方便后续比较答案正误。题目文本要通俗易懂，一些不常见的规则或定义需在题目中进行解释，不要添加对解题毫无帮助的“干扰约束”与规则定义，避免出现规则噪音大，逻辑信息量小的情况。题目需要通过多步推理才能求解，尽最大努力提示题目的趣味性和逻辑密度，题目需要有较大的挑战性，杜绝送分题。
            注意事项：
            1:题面文本必须包含对答案格式的说明并给出一致格式的示例(因为我们之后会使用 if <做题者答案>==<造题框架给出的标准答案>： 来判断做题者答案正确性，会对答案格式要求较严苛，尽量以数值，对象名称，python字典，列表，固定格式字符串等易评估的形式输出每个小问的答案，不要有自然语言等其他不好等价评估的答案格式）。
            2：确保解题过程需要结合多条规则进行多步推演。在这个过程中要区分“题目环境”与“显见线索”：“题目环境”包含解题必备的信息；而“显见线索”则除解题必备信息外，让玩家“无需思考即可直接填空”的线索，要避免“显见线索”的出现。
            3：输出的题干文本中严禁出现题目的生成逻辑，唯一性验证，解题思路提示等与玩家解题无关的信息（answer: 除外），这些信息体现在造题逻辑中即可（要区别1:题目条件与约束：渲染给玩家的、需要推理的约束条件与2:唯一解保证验证模块：内部使用的，不暴露、确保题目有唯一解的手段，但是如果为了达成唯一解而新增了一些约束，这些约束应该暴露在最终题目文本中。）
            4：造题框架仍需保持能生成200+不同题目的能力，以及造题逻辑保留唯一解验证模块。
            5：yaml和python造题代码执行结果必须与题面规则的自然语言描述保持一致。不能“对机器作弊”，因为脚本内部拥有完整信息能跑通，而根据其输出文本解题的人类（或AI）完全由于信息缺失而无法求解。
            请输出拓展方案，拓展后完整的python文件和拓展后完整的yaml文件，务必严格按以下格式输出：
            #### Expansion plan and specific parts
            <拓展方案及具体部分>
            #### Expansion plan and specific parts
            #### final code begin
            <拓展后完整的python文件>
            #### final code end
            #### final yaml begin
            <拓展后完整的yaml文件>
            #### final yaml end
            """
        ]

        step_names = ["1. 核心生成机制", "2. 逻辑算子泛化", "3. 逻辑关系扩充"]

        for i, prompt_tmpl in enumerate(steps_prompts):
            print(f"--- 执行增强: {step_names[i]} ---")
            step_content = prompt_tmpl.format(syntax_doc, current_yaml, current_python)
            
            try:
                msg = [{"role": "user", "content": step_content}]
                if state["model_client"] is not None:
                    response_content = await self._call_model(state,{'messages': msg})
                else:
                    response_content = await self._call_model(state,{'prompt': {'messages': msg}})
                
                temp_yaml, temp_code = self.extract_yaml_and_code(response_content)
                print(response_content)
                if temp_yaml:
                    current_yaml = temp_yaml
                    current_python = temp_code
                    print(f"  √ {step_names[i]} 成功")
                else:
                    print(f"  ! {step_names[i]} 未提取到完整代码，保留上一版")


            except Exception as e:
                return {**state, "error_info": f"增强阶段 {step_names[i]} 失败: {str(e)}"}
        if not current_yaml:
            return {
                **state,
                "need_data_augment": False,
                "error_info": None
            }

        else:
            return {
                **state,
                "current_yaml_content": current_yaml,
                "current_python_code": current_python,
                "need_data_augment": False,
                "error_info": None
            }

    async def evaluate_problem(self, state: WorkflowState) -> WorkflowState:
        """评估问题合理性"""
        if not state["model_eval_final"]:
            return {**state, "current_question_index": state["current_question_index"] + 1}
        
        if not state["translator_output"]:
            return {**state, "current_question_index": state["current_question_index"] + 1, "error_info": "没有评估输出"}
        
        print(f"\n=== 开始问题评估阶段 ===")
        current_yaml = state["current_yaml_content"] or ""
        current_python = state["current_python_code"] or ""
        syntax_doc = state.get("reusable_stage_content", "")
        translator_output = state["translator_output"] or ""
        
        # 保持原有的评估Prompt
        evaluation_content = f"""当前YAML和Python代码：
语法文档：
{syntax_doc}
当前YAML内容：
{current_yaml}
当前Python代码：
{current_python}
生成的题目及答案：
{translator_output}
你作为一名世界顶级的逻辑谜题设计师。需完成以下几个任务。
任务一：从以下方面进行评估，判断题目质量
1：上述的数学问题题面和答案是否清晰合理，包含解题所需的必要信息，并且题面文本必须包含对答案格式的说明并给出一致格式的示例(因为我们之后会使用 if <做题者答案>==<造题框架给出的标准答案>： 来判断做题者答案正确性，会对答案格式要求较严苛，尽量以数值，对象名称，python字典，列表，固定格式字符串等易评估的形式输出每个小问的答案，不要有自然语言等其他不好等价评估的答案格式）。但你不需要评估答案的正确性。多个小问请分别放置在queries字段的q1,q2,...,qn里，万一你放在一起，不同小问答案请用====拼接。小问数量不要超过3个。
2：题目的逻辑深度是否足够，确保解题过程需要结合多条规则进行多步推演。在这个过程中要区分“题目环境”与“显见线索”：“题目环境”包含解题必备的信息；而“显见线索”则除解题必备信息外，让玩家“无需思考即可直接填空”的线索，要避免“显见线索”的出现。
3：输出的题干文本中严禁出现题目的生成逻辑，唯一性验证，解题思路提示等与玩家解题无关的信息（answer: 除外），这些信息体现在造题逻辑中即可（要区别1:题目条件与约束：渲染给玩家的、需要推理的约束条件与2:唯一解保证验证模块：内部使用的，不暴露、确保题目有唯一解的手段，但是如果为了达成唯一解而新增了一些约束，这些约束应该暴露在最终题目文本中。）
4：修改后的造题框架仍需保持能生成200+不同题目的能力，以及造题逻辑保留唯一解验证模块。
5：yaml和python造题代码执行结果必须与题面规则的自然语言描述保持一致。不能“对机器作弊”，因为脚本内部拥有完整信息能跑通，而根据其输出文本解题的人类（或AI）完全由于信息缺失而无法求解。
任务二：
根据低质量原因对yaml和python脚本造题框架逐条给出具体的修改或重构方案，既要在造题逻辑中彻底改进，也要在最终显现的题目文本中彻底改进,最终的渲染出给玩家的题目自然语言描述文本及答案要与解题框架逻辑保持一致对应。
任务三：
请严格按照修改意见逐条检查并修正，最终给出修改后完整的yaml和python代码。
最后请务必严格按以下结构化格式输出：
## Task 1 begin
高质量题目: <是/否>
评判原因：<导致题目质量低的原因>
## Task 1 end
## Task 2 begin
修改意见：<逐条给出具体可行的修改方案>
## Task 2 end
## Task 3 begin
#### final code begin
<修改后完整的python代码>
#### final code end
#### final yaml begin
<修改后完整的yaml>
#### final yaml end
## Task 3 end
"""
        try:
            msg = [{"role": "user", "content": evaluation_content}]
            if state["model_client"] is not None:
                response_content = await self._call_model(state,{'messages': msg})
            else:
                response_content = await self._call_model(state,{'prompt': {'messages': msg}})
                
            with open(os.path.join(state["current_question_folder"], "evaluation_result.txt"), 'w', encoding='utf-8') as f:
                f.write(response_content)
            print(response_content)
            is_valid = "高质量题目: 是" in response_content
            
            if is_valid:
                current_q_name = state["question_names"][state["current_question_index"]]
                q_type = state["question_types"][state["current_question_index"]]
                
                new_state = {
                    **state,
                    "current_question_index": state["current_question_index"] + 1,
                    "debug_times": state["debug_times"] + state["attempt_count"]
                }
                
                if current_q_name not in state["success_list"]:
                    print(f"✅ 问题 '{current_q_name}' 评估通过")
                    new_state["success_list"] = state["success_list"] + [current_q_name]
                    # === 更新类别计数 ===
                    if q_type == "original":
                        new_state["original_success_count"] = state["original_success_count"] + 1
                    else:
                        new_state["expanded_success_count"] = state["expanded_success_count"] + 1
                
                return new_state
            else:
                print(f"❌ 评估未通过，已生成修正内容")
                yaml_content, python_code = self.extract_yaml_and_code(response_content)
                if not yaml_content:
                    return {
                        **state,
                        "error_info": "评估不通过，已生成修正内容"
                        #"attempt_count": state["attempt_count"] + 1
                    }
                else:
                    return {
                        **state,
                        "current_yaml_content": yaml_content,
                        "current_python_code": python_code,
                        "error_info": "评估不通过，已生成修正内容"
                        #"attempt_count": state["attempt_count"] + 1
                    }
        except Exception as e:
            return {**state, "error_info": f"评估失败: {str(e)}"}

    async def finalize(self, state: WorkflowState) -> WorkflowState:
        """最终处理"""
        print(f"\n{'='*60}")
        print("✅ 所有处理完成！")
        print(f"总问题数: {len(state['question_names'])}")
        print(f"成功列表: {state['success_list']}")
        print(f" - 原题成功: {state['original_success_count']}")
        print(f" - 拓展题成功: {state['expanded_success_count']}")
        print(f"总调试次数: {state['debug_times']}")
        print(f"{'='*60}")
        
        if state["model_client"] is not None:
            try:
                await state["model_client"].close()
            except:
                pass
        return state

    # --- 辅助方法保持不变 (save_before_success_state, extract_..., run_output_py...) ---
    # 为了代码简洁，这部分逻辑与原代码一致，略去不重复粘贴，
    # 但实际运行代码中必须包含 extract_yaml_and_code, save_yaml_and_code 等所有原有的工具函数。
    # 这里显式写出 extract_yaml_and_code 以防报错
    
    def extract_yaml_and_code(self, text):
        yaml_pattern = r'## yaml begin\s*(.*?)\s*## yaml end'
        yaml_matches = re.findall(yaml_pattern, text, re.DOTALL)
        yaml_content = None
        if yaml_matches:
            yaml_content = yaml_matches[-1].strip()
            # 去除可能的markdown标记
            if yaml_content.startswith("```yaml"): yaml_content = yaml_content.replace("```yaml", "").replace("```", "").strip()
            elif yaml_content.startswith("```"): yaml_content = yaml_content.replace("```", "").strip()
        
        code_pattern = r'## python begin\s*(.*?)\s*## python end'
        code_matches = re.findall(code_pattern, text, re.DOTALL)
        python_code = None
        if code_matches:
            python_code = code_matches[-1].strip()
            if python_code.startswith("```python"): python_code = python_code.replace("```python", "").replace("```", "").strip()
            elif python_code.startswith("```"): python_code = python_code.replace("```", "").strip()
        
        return yaml_content, python_code

    def extract_debug_analysis(self, text):
        pattern = r'#### Causes and Improvement Plans begin\s*(.*?)\s*#### Causes and Improvement Plans end'
        matches = re.findall(pattern, text, re.DOTALL)
        if matches:
            content = matches[-1].strip()
            return content.replace("```", "").strip()
        return None

    def extract_question_content(self, text, question_num):
        pattern = rf'# question {question_num} begin\s*(.*?)\s*# question {question_num} end'
        matches = re.findall(pattern, text, re.DOTALL)
        return matches[-1].strip() if matches else None

    def extract_error_info(self, error_output):
        if not error_output: return "未知错误"
        error_lines = error_output.strip().split('\n')
        # 简化提取逻辑
        return '\n'.join(error_lines) 

    def run_output_py_and_get_error(self, workspace, question_name):
        """运行output.py文件并获取其输出作为错误信息"""
        output_py_path = os.path.join(workspace, f'temp/{question_name}_synthesizer.py')
        #output_py_path = f'temp.{question_name}_synthesizer'
        if not os.path.exists(output_py_path):
            print("not exist")
            print(output_py_path)
            return None, None
        
        try:
            result = subprocess.run(
                ['python','-m', f'temp.{question_name}_synthesizer'],
                capture_output=True, 
                text=True, 
                timeout=180,
                env={**os.environ, 'PYTHONIOENCODING': 'utf-8'}
            )
            
            full_output = ""
            if result.stdout:
                full_output += f"STDOUT:\n{result.stdout}\n"
            if result.stderr:
                full_output += f"STDERR:\n{result.stderr}\n"
            
            try:
                os.remove(output_py_path)
            except:
                pass
            
            return full_output.strip() if full_output.strip() else "运行无输出", result
            
        except subprocess.TimeoutExpired:
            try:
                os.remove(output_py_path)
            except:
                pass
            return "执行超时", None
        except Exception as e:
            try:
                os.remove(output_py_path)
            except:
                pass
            return f"执行异常: {str(e)}", None

    def save_yaml_and_code(self, yaml_content, python_code, attempt_count, output_folder, each_question_name, workspace):
        """保存YAML内容和Python代码，并运行translator.py测试"""
        # 保存YAML文件
        yaml_filename = os.path.join(output_folder, f"{each_question_name}.yaml")
        with open(yaml_filename, 'w', encoding='utf-8') as f:
            f.write(yaml_content)
        
        # 保存Python代码
        if python_code:
            with open(os.path.join(workspace, f"{each_question_name}.py"), 'w', encoding='utf-8') as f:
                f.write(python_code)
        output_py_path = os.path.join(workspace, f'temp/{each_question_name}_synthesizer.py')
        if os.path.exists(output_py_path):
            try:
                os.remove(output_py_path)
            except:
                pass
        try:
            # 运行translator.py
            result = subprocess.run(
                ['python', os.path.join(workspace, 'translator.py'), '-t', yaml_filename],
                capture_output=True, 
                text=True, 
                timeout=180,
                env={**os.environ, 'PYTHONIOENCODING': 'utf-8'}
            )
            
            # 检查是否需要使用-c参数重新运行
            need_retry_with_c = (
                "toomanysolutionserror:" in result.stderr.lower() or 
                "nosolutionerror:" in result.stderr.lower() or
                "toomanysolutionserror:" in result.stdout.lower() or 
                "nosolutionerror:" in result.stdout.lower()
            )
            
            first_run_success = (
                result.returncode == 0 and 
                "answer:" in result.stdout.lower()
            )
            
            if need_retry_with_c and not first_run_success:
                try:
                    result_continue = subprocess.run(
                        ['python', os.path.join(workspace, 'translator.py'), '-t', yaml_filename, '-c'],
                        capture_output=True, 
                        text=True, 
                        timeout=180,
                        env={**os.environ, 'PYTHONIOENCODING': 'utf-8'}
                    )
                    
                    continue_run_success = (
                        result_continue.returncode == 0 and 
                        "answer:" in result_continue.stdout.lower()
                    )
                    
                    # 只有在带-c参数运行成功时才替换结果
                    if continue_run_success:
                        print("使用-c参数重新运行成功！")
                        result = result_continue
                    else:
                        print("使用-c参数重新运行仍未成功，继续使用原始结果")

                except subprocess.TimeoutExpired:
                    print("使用-c参数重新运行时超时，继续使用原始结果")
                    # 不替换result，继续使用第一次运行的结果
                except Exception as e:
                    print(f"使用-c参数重新运行时出现异常: {str(e)}，继续使用原始结果")
            
            # 检查是否生成了output.py文件
            output_py_path = os.path.join(workspace, f'temp/{each_question_name}_synthesizer.py')
            translator_success = (
                result.returncode == 0 and 
                "answer:" in result.stdout.lower()
            )
            
            if os.path.exists(output_py_path) and not translator_success:
                output_py_result, py_result = self.run_output_py_and_get_error(workspace, each_question_name)
                
                full_output = output_py_result
                
                success_condition = (
                    py_result and py_result.returncode == 0 and 
                    "answer:" in py_result.stdout.lower()
                )
                
                if success_condition:
                    return True, None, full_output
                else:
                    if py_result and py_result.returncode == 0 and "answer:" not in py_result.stdout.lower():
                        error_info = f"验证错误（无answer）:\n{full_output}"
                    else:
                        error_info = full_output.strip() if full_output.strip() else f"返回码: {getattr(py_result, 'returncode', '未知')}, 无错误信息"
                    
                    formatted_error = self.extract_error_info(error_info)
                    return False, formatted_error or error_info, None
            else:
                full_output = ""
                if result.stdout:
                    full_output += f"STDOUT:\n{result.stdout}\n"
                if result.stderr:
                    full_output += f"STDERR:\n{result.stderr}\n"
                
                success_condition = (
                    result.returncode == 0 and 
                    "answer:" in result.stdout.lower()
                )
                
                if success_condition:
                    return True, None, result.stdout
                else:
                    if result.returncode == 0 and "answer:" not in result.stdout.lower():
                        error_info = f"验证错误（无answer）:\n{result.stdout}"
                    else:
                        error_info = result.stderr.strip() if result.stderr.strip() else result.stdout.strip()
                        if not error_info:
                            error_info = f"返回码: {result.returncode}, 无错误信息"
                    
                    formatted_error = self.extract_error_info(error_info)
                    return False, formatted_error or error_info, None
                    
        except subprocess.TimeoutExpired:
            output_py_path = os.path.join(workspace, f'temp/{each_question_name}_synthesizer.py')
            if os.path.exists(output_py_path):
                try:
                    os.remove(output_py_path)
                except:
                    pass
            return False, "执行超时", None
        except Exception as e:
            output_py_path = os.path.join(workspace, f'temp/{each_question_name}_synthesizer.py')
            if os.path.exists(output_py_path):
                try:
                    os.remove(output_py_path)
                except:
                    pass
            return False, f"{each_question_name}执行异常: {str(e)}", None

    def save_before_success_state(self, state: WorkflowState):
        """保存成功前的状态到文件（每个问题只保存一次）"""
        # 检查是否已经保存过
        if state.get("has_saved_before_success", False):
            print("⚠️  成功前状态已经保存过，跳过本次保存")
            return
        
        if not state.get("before_success_yaml") and not state.get("before_success_error"):
            print("没有成功前的状态需要保存")
            return
        
        before_success_folder = os.path.join(state["current_question_folder"], "before_success")
        os.makedirs(before_success_folder, exist_ok=True)
        
        print(f"\n=== 保存成功前的状态到: {before_success_folder} ===")
        
        # 1. 保存成功前的YAML（报错的那个版本）
        if state["before_success_yaml"]:
            yaml_file = os.path.join(before_success_folder, "original_failed.yaml")
            with open(yaml_file, 'w', encoding='utf-8') as f:
                f.write(state["before_success_yaml"])
            print(f"✓ 保存成功前的YAML: {yaml_file}")
        
        # 2. 保存成功前的Python代码（报错的那个版本）
        if state["before_success_python"]:
            python_file = os.path.join(before_success_folder, "original_failed.py")
            with open(python_file, 'w', encoding='utf-8') as f:
                f.write(state["before_success_python"])
            print(f"✓ 保存成功前的Python代码: {python_file}")
        
        # 3. 保存成功前的错误信息
        if state["before_success_error"]:
            error_file = os.path.join(before_success_folder, "error_message.txt")
            with open(error_file, 'w', encoding='utf-8') as f:
                f.write(state["before_success_error"])
            print(f"✓ 保存错误信息: {error_file}")
        
        # 4. 保存debug分析内容
        if state.get("debug_analysis"):
            debug_file = os.path.join(before_success_folder, "debug_analysis.txt")
            with open(debug_file, 'w', encoding='utf-8') as f:
                f.write(state["debug_analysis"])
            print(f"✓ 保存debug分析: {debug_file}")
        
        # 5. 保存修正后的YAML（成功的版本）
        if state.get("current_yaml_content"):
            corrected_yaml_file = os.path.join(before_success_folder, "corrected_success.yaml")
            with open(corrected_yaml_file, 'w', encoding='utf-8') as f:
                f.write(state["current_yaml_content"])
            print(f"✓ 保存修正后的YAML（成功版本）: {corrected_yaml_file}")
        
        # 6. 保存修正后的Python代码（成功的版本）
        if state.get("current_python_code"):
            corrected_python_file = os.path.join(before_success_folder, "corrected_success.py")
            with open(corrected_python_file, 'w', encoding='utf-8') as f:
                f.write(state["current_python_code"])
            print(f"✓ 保存修正后的Python代码（成功版本）: {corrected_python_file}")
        
        print(f"成功前状态保存完成，共保存6个数据文件\n")


async def main_async():
    parser = argparse.ArgumentParser()
    parser.add_argument('-n', type=int, default=0, help='需要的拓展题成功数量')
    parser.add_argument('-question', type=str, help='原始数学问题')
    parser.add_argument('-question_name', type=str, help='问题名称') 
    parser.add_argument('-generate_questions', action='store_true', help='是否生成拓展问题(默认生成20个池子)')
    parser.add_argument('-model_eval_final', action='store_true')
    parser.add_argument('-data_augment', action='store_true')
    parser.add_argument("-workspace", type=str, default=".")
    parser.add_argument("-output_folder", type=str, default="stage_output")
    args = parser.parse_args()
    
    os.makedirs(args.output_folder, exist_ok=True)
    workflow = MathProblemWorkflow()
    
    initial_state = WorkflowState(
        n=args.n, # 目标拓展成功数
        original_question=args.question,
        question_name=args.question_name,
        generate_questions=args.generate_questions,
        model_eval_final=args.model_eval_final,
        data_augment=args.data_augment,
        workspace=args.workspace,
        output_folder=args.output_folder,
        model_name="ep-20250822145246-jc6j8",
        current_stage="initialize",
        attempt_count=0,
        total_attempt=1,
        max_attempts=30,
        debug_times=0,
        need_data_augment=True,
        has_saved_before_success=False,
        generated_questions=[],
        question_names=[],
        question_types=[], # 初始化
        prepared_stages=[],
        current_question_index=0,
        current_yaml_content=None,
        current_python_code=None,
        translator_output=None,
        error_info=None,
        success_list=[],
        original_success_count=0, # 初始化
        expanded_success_count=0, # 初始化
        target_expanded_success=args.n, # 初始化
        before_success_yaml=None,
        before_success_python=None,
        before_success_error=None,
        debug_analysis=None,
        base_output_folder=args.output_folder,
        current_attempt_folder="",
        current_question_folder="",
        model_client=None,
        conversation_history=[],
        reusable_stage_content=None,
        final_stage_content_list=[]
    )
    
    config = {"recursion_limit": 5000}
    await workflow.graph.ainvoke(initial_state, config=config)

def main():
    asyncio.run(main_async())

if __name__ == "__main__":
    main()
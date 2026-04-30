#!/bin/bash

INPUT_FILE="./Logicpro_100.jsonl"
OUTPUT_BASE_FOLDER="results_eval_data"
LOG_FILE="processing_results.log"
META_DIR="temp_results_meta" # 用于存放每个并行任务的统计结果
TEMP_FILE_DIR="temp_logs"    # 用于存放每个任务的原始输出日志

# 并行数设置
MAX_JOBS=20

mkdir -p "$OUTPUT_BASE_FOLDER"
mkdir -p "$META_DIR"
mkdir -p "$TEMP_FILE_DIR"
# 清空之前的 meta 数据
rm -f "$META_DIR"/*

# --- 1. 预先读取所有原始 ID ---
echo "正在读取原始输入文件中的 ID..."
mapfile -t all_original_ids < <(jq -r '.id' "$INPUT_FILE")
total_questions=${#all_original_ids[@]}

echo "总问题数: $total_questions"
echo "开始并行处理 (并发数: $MAX_JOBS)..."

# --- 定义单个任务的处理函数 ---
process_task() {
    local line="$1"
    
    # 解析 JSON
    local id=$(jq -r '.id' <<< "$line")
    local question=$(jq -r '.question' <<< "$line")
    local answer=$(jq -r '.answer' <<< "$line")
    local output_folder="$OUTPUT_BASE_FOLDER/$id"
    local meta_file="$META_DIR/${id}.meta"
    local temp_file="$TEMP_FILE_DIR/${id}.log"

    # 将 answer 拼接到 question 后面
    local full_question="${question} answer: ${answer}"

    echo "[开始] ID: $id"

    # 运行 Python 脚本
    python -u run_agent_full_stage.py \
        -question "$full_question" \
        -question_name "$id" \
        -data_augment \
        -model_eval_final \
        -output_folder "$output_folder" > "$temp_file" 2>&1
    #   -data_augment       -generate_questions \  -model_eval_final         
    # ============================================================
    # 修复逻辑：提取并转换 Python 格式的列表为标准 JSON
    # ============================================================
    
    # 1. 提取“总调试次数”
    local debug_raw=$(grep "总调试次数:" "$temp_file" | tail -n 1)
    local debug_val=$(echo "$debug_raw" | sed 's/.*总调试次数: //' | tr -d '[:space:]')

    # 2. 提取“成功列表”并转换单引号为双引号以便 jq 解析
    local success_raw=$(grep "成功列表:" "$temp_file" | tail -n 1)
    # 关键修改：将 ' 替换为 "
    local success_json=$(echo "$success_raw" | sed "s/.*成功列表: //; s/'/\"/g")

    # --- 数据校验与解析 ---
    local final_debug_val=0
    local success_ids=""

    # 验证 debug_val 是否为数字
    if [[ "$debug_val" =~ ^[0-9]+([.][0-9]+)?$ ]]; then
        final_debug_val="$debug_val"
    fi

    # 验证并解析 success_json
    if [[ -n "$success_json" ]] && jq -e 'type=="array"' <<< "$success_json" >/dev/null 2>&1; then
        success_ids=$(jq -r '.[] | select(.!=null)' <<< "$success_json" | tr '\n' ' ')
    else
        echo "Warning: ID $id 成功列表解析异常，原始内容: $success_raw" >> "$temp_file"
    fi

    # 写入结果文件 (第一行存次数，第二行存成功的 Token)
    echo "$final_debug_val" > "$meta_file"
    echo "$success_ids" >> "$meta_file"

    echo "[完成] ID: $id"
}

export -f process_task
export INPUT_FILE OUTPUT_BASE_FOLDER META_DIR TEMP_FILE_DIR

# --- 主循环 ---
current_jobs=0
while IFS= read -r line; do
    [[ -z "$line" ]] && continue

    process_task "$line" &
    
    ((current_jobs++))

    if [[ "$current_jobs" -ge "$MAX_JOBS" ]]; then
        wait -n
        current_jobs=$(jobs -r | wc -l)
    fi
done < "$INPUT_FILE"

wait

echo "所有任务处理完毕，正在汇总统计..."

# --- 汇总统计与差集计算 ---
declare -A successful_base_ids_map
debug_times_total=0
success_tokens_count=0 
success_list=() 
success_tokens_list=()

for meta in "$META_DIR"/*.meta; do
    [ -e "$meta" ] || continue
    
    # 读取调试次数，如果为空则默认为 0
    local_debug=$(sed -n '1p' "$meta")
    local_debug=${local_debug:-0}
    
    # 修复 awk 计算逻辑，避免三元运算报错
    debug_times_total=$(awk "BEGIN {print $debug_times_total + $local_debug}")
    
    local_ids=$(sed -n '2p' "$meta")
    
    for sid in $local_ids; do
        ((success_tokens_count++))
        success_tokens_list+=("$sid")
        
        # 提取 Base ID (处理 id_0 这种后缀)
        base_id="${sid%_*}"
        
        if [[ -z "${successful_base_ids_map[$base_id]}" ]]; then
            successful_base_ids_map["$base_id"]=1
            success_list+=("$base_id")
        fi
    done
done

# --- 筛选失败列表 ---
failed_list=()
success_questions_count=0

for original_id in "${all_original_ids[@]}"; do
    if [[ -n "${successful_base_ids_map[$original_id]}" ]]; then
        ((success_questions_count++))
    else
        failed_list+=("$original_id")
    fi
done

# --- 计算结果 ---
if [ "$total_questions" -gt 0 ]; then
    success_rate=$(awk "BEGIN {printf \"%.2f\", $success_questions_count / $total_questions * 100}")
else
    success_rate="0.00"
fi

if [ "$success_tokens_count" -gt 0 ]; then
    avg_debug_times=$(awk "BEGIN {printf \"%.4f\", $debug_times_total / $success_tokens_count}")
else
    avg_debug_times="0.0000"
fi

# 排序输出
IFS=$'\n' sorted_success_list=($(sort <<<"${success_list[*]}"))
IFS=$'\n' sorted_success_tokens_list=($(sort <<<"${success_tokens_list[*]}"))
IFS=$' \t\n'

# 输出汇总
{
echo "=== 处理完成 ==="
echo "总问题数: $total_questions"
echo "解决问题数 (至少有一个解): $success_questions_count"
echo "未解决问题数: ${#failed_list[@]}"
echo "问题解决率: $success_rate%"
echo "总成功Token数: $success_tokens_count"
echo "平均 Debug_times (Per Success Token): $avg_debug_times"
echo "------------------------------------------------"
echo "成功的问题ID列表 (Success Base IDs):"
for id in "${sorted_success_list[@]}"; do echo "- $id"; done
echo "------------------------------------------------"
echo "所有成功Token列表 (All Success Tokens):"
for token in "${sorted_success_tokens_list[@]}"; do echo "- $token"; done
echo "------------------------------------------------"
echo "失败 ID 列表 (Failed IDs):"
for id in "${failed_list[@]}"; do echo "- $id"; done
} | tee "$LOG_FILE"

echo "汇总日志已保存至: $LOG_FILE"
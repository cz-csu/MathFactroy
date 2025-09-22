cd /mnt/omniSSD/user_workspace/xiongkai/smt-master
# mkdir -p /mnt/PuzzleClone/experiments_7_29/quantity-valid/44-chess/log
# mkdir -p /mnt/PuzzleClone/experiments_7_29/quantity-valid/9-vase-limited_space7/log

# for i in $(seq 1 20); do
#     nohup python translator.py -d /mnt/PuzzleClone/puzzle_clone_public_7_29/specs-mark/44-chess.json -o /mnt/PuzzleClone/experiments_7_29/quantity-valid/44-chess/44-chess-p${i}.jsonl -n 5000 > /mnt/PuzzleClone/experiments_7_29/quantity-valid/44-chess/log/${i}.log 2>&1 &
# done

# for i in $(seq 1 20); do
#     nohup python translator.py -d /mnt/PuzzleClone/puzzle_clone_public_7_29/specs-mark/9-vase-limited_space.json -o /mnt/PuzzleClone/experiments_7_29/quantity-valid/9-vase-limited_space7/9-vase-p${i}.jsonl -n 5000 > /mnt/PuzzleClone/experiments_7_29/quantity-valid/9-vase-limited_space7/log/${i}.log 2>&1 &
# done

# for i in {1..20}; do
#     nohup python translator.py -d /mnt/PuzzleClone/smt-synthesis/specs/basic/26-job.json -o /mnt/PuzzleClone/smt-synthesis/job/26-job-f${i}.jsonl -n 50 > /mnt/workspace/log/translator_${i}.log 2>&1 &
# done

# python translator.py -d /mnt/PuzzleClone/puzzle_clone_public_7_29/specs-mark/9-vase.json -o /mnt/PuzzleClone/experiments_7_29/quantity-valid/9-vase/9-vase-1000.jsonl -n 1000 > /mnt/PuzzleClone/experiments_7_29/quantity-valid/9-vase/log/9-vase-1000.log 2>&1 &

# for i in $(seq 21 24); do
#     n=$((i*50))
#     nohup python translator.py \
#         -d /mnt/PuzzleClone/puzzle_clone_public_7_29/specs-mark/9-vase.json \
#         -o /mnt/PuzzleClone/experiments_7_29/quantity-valid/9-vase/9-vase-${n}.jsonl \
#         -n ${n} > /mnt/PuzzleClone/experiments_7_29/quantity-valid/9-vase/log/9-vase-${n}.log 2>&1 &
# done

# mkdir -p /mnt/PuzzleClone/experiments_7_29/quantity-valid/A14-trams/log
# mkdir -p /mnt/PuzzleClone/experiments_7_29/quantity-valid/A14-trams/check_duplicate

# for i in $(seq 1 24); do
#     n=$((i*50))
#     nohup python translator.py \
#         -d /mnt/PuzzleClone/puzzle_clone_public_7_29/specs-mark/A14-trams.json \
#         -o /mnt/PuzzleClone/experiments_7_29/quantity-valid/A14-trams/A14-trams-${n}.jsonl \
#         -n ${n} > /mnt/PuzzleClone/experiments_7_29/quantity-valid/A14-trams/log/A14-trams-${n}.log 2>&1 &
# done

# for i in $(seq 1 9); do
#     n=$((i*100))
#     nohup python translator.py \
#         -d /mnt/PuzzleClone/puzzle_clone_public_7_29/specs-mark/28-exam.json \
#         -o /mnt/PuzzleClone/experiments_7_29/quantity-valid/28-exam/28-exam-${n}.jsonl \
#         -n ${n} > /mnt/PuzzleClone/experiments_7_29/quantity-valid/28-exam/log/28-exam-${n}.log 2>&1 &
# done


cd /mnt/PuzzleClone

mkdir -p /mnt/PuzzleClone/experiments_7_29/quantity-valid/9-vase-split-7/check_duplicate

# 检查重复
python check_duplicate.py detail -i /mnt/PuzzleClone/experiments_7_29/quantity-valid/9-vase-split-7 -o /mnt/PuzzleClone/experiments_7_29/quantity-valid/9-vase-split-7/check_duplicate/duplicate_detail.txt
# 生成重复数据的汇总报告
python check_duplicate.py overview -i /mnt/PuzzleClone/experiments_7_29/quantity-valid/9-vase-split-7 -o /mnt/PuzzleClone/experiments_7_29/quantity-valid/9-vase-split-7/check_duplicate/duplicate_overview.csv
# 可视化去重结果
python visualize_duplicate.py -i /mnt/PuzzleClone/experiments_7_29/quantity-valid/9-vase-split-7/check_duplicate/duplicate_overview.csv -o /mnt/PuzzleClone/experiments_7_29/quantity-valid/9-vase-split-7/check_duplicate/duplicate_report.png

# # 检查重复
# python check_duplicate.py detail -i /mnt/PuzzleClone/experiments_7_29/quantity-valid/9-vase-split -o /mnt/PuzzleClone/experiments_7_29/quantity-valid/9-vase-split/check_duplicate/duplicate_detail.txt
# # 生成重复数据的汇总报告
# python check_duplicate.py overview -i /mnt/PuzzleClone/experiments_7_29/quantity-valid/9-vase-split -o /mnt/PuzzleClone/experiments_7_29/quantity-valid/9-vase-split/check_duplicate/duplicate_overview.csv
# # 可视化去重结果
# python visualize_duplicate.py -i /mnt/PuzzleClone/experiments_7_29/quantity-valid/9-vase-split/check_duplicate/duplicate_overview.csv -o /mnt/PuzzleClone/experiments_7_29/quantity-valid/9-vase-split/check_duplicate/duplicate_report.png


# # 检查重复
# python check_duplicate.py detail -i /mnt/PuzzleClone/experiments_7_29/quantity-valid/A14-trams -o /mnt/PuzzleClone/experiments_7_29/quantity-valid/A14-trams/check_duplicate/duplicate_detail.txt
# # 生成重复数据的汇总报告
# python check_duplicate.py overview -i /mnt/PuzzleClone/experiments_7_29/quantity-valid/A14-trams -o /mnt/PuzzleClone/experiments_7_29/quantity-valid/A14-trams/check_duplicate/duplicate_overview.csv
# # 可视化去重结果
# python visualize_duplicate.py -i /mnt/PuzzleClone/experiments_7_29/quantity-valid/A14-trams/check_duplicate/duplicate_overview.csv -o /mnt/PuzzleClone/experiments_7_29/quantity-valid/A14-trams/check_duplicate/duplicate_report.png

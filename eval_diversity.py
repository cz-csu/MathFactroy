import json
import os
import numpy as np
from collections import defaultdict
from nltk.translate.bleu_score import sentence_bleu, SmoothingFunction
from sentence_transformers import SentenceTransformer, util

def read_jsonl_file(file_path):
    """读取jsonl文件，提取problem和answer字段"""
    data = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    item = json.loads(line)
                    if 'problem' in item and 'answer' in item:
                        data.append({
                            'problem': item['problem'],
                            'answer': item['answer']
                        })
    except Exception as e:
        print(f"读取文件 {file_path} 时出错: {e}")
    return data

def calculate_self_bleu(texts):
    """计算一组文本的self-BLEU值"""
    if len(texts) < 2:
        return 0.0
    
    # 平滑函数
    smoothing = SmoothingFunction().method1
    bleu_scores = []
    
    # 对于每个文本，计算它与其他所有文本的BLEU分数的平均值
    for i in range(len(texts)):
        reference = texts[i]
        # 将当前文本作为参考，其他所有文本作为候选
        for j in range(len(texts)):
            if i != j:
                candidate = texts[j]
                # 计算BLEU-4分数
                try:
                    # 将文本分词（这里简单按空格分词，您可以根据实际情况调整）
                    reference_tokens = reference.split()
                    candidate_tokens = candidate.split()
                    
                    # 计算BLEU分数
                    bleu = sentence_bleu([reference_tokens], candidate_tokens, 
                                        weights=(0.25, 0.25, 0.25, 0.25),
                                        smoothing_function=smoothing)
                    bleu_scores.append(bleu)
                except Exception as e:
                    print(f"计算BLEU时出错: {e}")
                    continue
    
    if len(bleu_scores) == 0:
        return 0.0
    
    # 返回平均self-BLEU
    return np.mean(bleu_scores)

def calculate_aps(texts, model):
    """计算一组文本的APS (Average Pairwise Similarity)，使用 Sentence Transformer"""
    if len(texts) < 2:
        return 0.0
    
    try:
        # 使用传入的 stsb-roberta-large 模型将文本编码为嵌入向量
        # convert_to_tensor=True 会返回 PyTorch 张量，便于利用 GPU/CPU 加速计算
        embeddings = model.encode(texts, convert_to_tensor=True)
        
        # 计算余弦相似度矩阵
        cosine_scores = util.cos_sim(embeddings, embeddings).cpu().numpy()
        
        # 提取上三角矩阵的值（不包括对角线，因为对角线是自身与自身的相似度1.0）
        n = cosine_scores.shape[0]
        upper_tri_indices = np.triu_indices(n, k=1)
        pairwise_similarities = cosine_scores[upper_tri_indices]
        
        if len(pairwise_similarities) == 0:
            return 0.0
            
        # 返回平均成对相似度
        return np.mean(pairwise_similarities)
    except Exception as e:
        print(f"计算APS时出错: {e}")
        return 0.0

def calculate_vocab_size(texts):
    """计算一组文本的Vocabulary Size (词表大小)"""
    vocab = set()
    for text in texts:
        # 简单按空格分词，与Self-BLEU的分词方式保持一致
        tokens = text.split()
        vocab.update(tokens)
    return len(vocab)

def main():
    # ID列表
    id_list =['logicpro_lc2005', 'logicpro_lc2512', 'logicpro_lc1197', 'logicpro_lc383', 'logicpro_lc1942', 'logicpro_lc1797', 'logicpro_lc338', 'logicpro_lc2157',  'logicpro_lc263', 'logicpro_lc1253']
    
    # 基础路径
    base_path = "./results"
    
    # 存储每个ID的各种分数
    self_bleu_scores = {}
    aps_scores = {}
    vocab_sizes = {}
    
    # 全局加载模型，避免在循环中重复加载
    print("正在加载 Sentence Transformer 模型 (stsb-roberta-large)...")
    # 如果本地没有该模型，它会自动从Hugging Face下载
    try:
        model = SentenceTransformer('stsb-roberta-large')
        print("模型加载完成！\n")
    except Exception as e:
        print(f"加载模型失败: {e}")
        return
    
    # 遍历每个ID
    for id_name in id_list:
        file_path = os.path.join(base_path, f"{id_name}.jsonl")
        
        if not os.path.exists(file_path):
            print(f"警告: 文件 {file_path} 不存在，跳过")
            continue
        
        print(f"处理ID: {id_name}")
        
        # 读取数据
        data = read_jsonl_file(file_path)
        
        if len(data) == 0:
            print(f"  警告: {id_name} 没有有效数据")
            continue
        
        print(f"  读取到 {len(data)} 条数据")
        
        # 提取problem和answer拼接后的文本
        combined_texts = [f"{item['problem']} [SEP] {item['answer']}" for item in data]
        
        # 计算各种指标
        self_bleu = calculate_self_bleu(combined_texts)
        # 将模型传入 APS 计算函数
        aps = calculate_aps(combined_texts, model)
        vocab = calculate_vocab_size(combined_texts)
        
        # 记录分数
        self_bleu_scores[id_name] = self_bleu
        aps_scores[id_name] = aps
        vocab_sizes[id_name] = vocab
        
        print(f"  Self-BLEU: {self_bleu:.4f}")
        print(f"  APS:       {aps:.4f}")
        print(f"  Vocab Size: {vocab}")
        print()
    
    # 统计结果
    if self_bleu_scores:
        print("=" * 60)
        print("统计结果:")
        print(f"{'ID':<20} | {'Self-BLEU':<10} | {'APS':<10} | {'Vocab':<10}")
        print("-" * 60)
        
        for id_name in self_bleu_scores.keys():
            print(f"{id_name:<20} | {self_bleu_scores[id_name]:.4f}      | {aps_scores[id_name]:.4f}     | {vocab_sizes[id_name]}")
        
        print("=" * 60)
        
        # 计算并打印汇总统计
        print("\n[Self-BLEU 统计]")
        print(f"平均值: {np.mean(list(self_bleu_scores.values())):.4f}")
        print(f"标准差: {np.std(list(self_bleu_scores.values())):.4f}")
        print(f"最小值: {min(self_bleu_scores.values()):.4f}")
        print(f"最大值: {max(self_bleu_scores.values()):.4f}")
        
        print("\n[APS (基于 stsb-roberta-large) 统计]")
        print(f"平均值: {np.mean(list(aps_scores.values())):.4f}")
        print(f"标准差: {np.std(list(aps_scores.values())):.4f}")
        print(f"最小值: {min(aps_scores.values()):.4f}")
        print(f"最大值: {max(aps_scores.values()):.4f}")
        
        print("\n[Vocab Size 统计]")
        print(f"平均值: {np.mean(list(vocab_sizes.values())):.1f}")
        print(f"标准差: {np.std(list(vocab_sizes.values())):.1f}")
        print(f"最小值: {min(vocab_sizes.values())}")
        print(f"最大值: {max(vocab_sizes.values())}")
        
    else:
        print("没有成功处理任何ID")

if __name__ == "__main__":
    main()
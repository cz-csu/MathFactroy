# MathFactory

**A Multi-Agent DSL Harness for Synthetic Math Problem Generation**

---

## 🌐 Language / 语言

* [English](#english-version)
* [中文](#中文版本)

---

# English Version

## Overview

MathFactory is a multi-agent framework designed to automatically generate high-quality synthetic math problems using a DSL (Domain-Specific Language). It integrates generation, debugging, validation, and evaluation into a unified pipeline.

### 🧠 Pipeline Overview

> 📌 *Insert your main pipeline figure here*

```md
![Pipeline](https://via.placeholder.com/200)
```

---

## 🚀 Run Agent

### Full Pipeline

Run the complete agent workflow:

```bash
bash run_agent_full_stage.bash
```

### Simplified Pipeline (2-stage)

Use trained models with only **coding + debugging stages**:

```bash
bash run_agent_2_stage.bash
```

### Output

After execution, logs will include:

* Number of successful YAMLs
* ID list
* Average debug rounds

---

## 🤖 Model Invocation

### 1. Local API (Default)

* HTTP endpoint:

  ```
  http://<your-ip>:6667/model
  ```
* No API key required

### 2. External API (Optional)

Supports:

* DeepSeek
* GPT-4o
* GPT-5
* O3

You need to:

* Provide App ID & Secret
* Uncomment corresponding code

### Features

* Unified `_call_model` interface
* 5 retries with 2-second delay
* Async support with configurable timeout

---

## 🔍 Post-processing

### Step 1: Model-based Re-judging

```bash
python postprocessing_judge.py
```

Two stages:

1. Solve problem independently
2. Verify:

   * Problem
   * Answer
   * Generation script
   * Previous reasoning

### Step 2: Human Review

Final high-quality dataset is curated manually.

---

## 📊 Direct Agent Performance Evaluation

### Step 0: Generate Samples

```bash
python batch_translator.py
```

Each YAML → 20 generated problems

---

### 1. Efficiency

* **Pass Rate** → from logs
* **Debug Rounds** → from logs
* **Usable Rate** → after post-processing

---

### 2. Difficulty

```bash
python eval_script_len.py
python eval_usable_accuracy.py
```

* Script Length
* Usable Accuracy

---

### 3. Diversity

```bash
python eval_diversity.py
```

---

## 📦 Dataset

* Basic Dataset
* High-Difficulty Dataset

---

## 🔗 Reference

For preprocessing and answer evaluation, see:
👉 [https://github.com/puzzleclone/PuzzleClone/tree/main](https://github.com/puzzleclone/PuzzleClone/tree/main)

---

# 中文版本

## 项目概述

MathFactory 是一个基于多智能体（Multi-Agent）的数学题合成框架，利用 DSL（领域专用语言）自动生成高质量数学问题，并集成了生成、调试、验证与评估的完整流程。

### 🧠 Pipeline 总览

> 📌 *在此处插入论文主图*

```md
![Pipeline](Fig/pipeline.png)
```

---

## 🚀 Agent 运行

### 全流程运行

```bash
bash run_agent_full_stage.bash
```

### 精简流程（2阶段）

仅保留：

* 编码（Coding）
* 调试（Debugging）

```bash
bash run_agent_2_stage.bash
```

### 输出内容

运行完成后，log 中包含：

* 成功生成的 YAML 数量
* 成功 ID 列表
* 平均 Debug 轮数

---

## 🤖 模型调用说明

### 1. 本地 API（默认）

* 地址：

  ```
  http://<你的IP>:6667/model
  ```
* 无需 API Key

### 2. 外部 API（可选）

支持：

* DeepSeek
* GPT-4o
* GPT-5
* O3

需要：

* 配置 App ID 和 Secret
* 取消代码注释

### 特性

* 统一 `_call_model` 接口
* 自动重试（5 次，间隔 2 秒）
* 支持异步调用和超时控制

---

## 🔍 后处理阶段

### Step 1：模型复判

```bash
python postprocessing_judge.py
```

包含两个阶段：

1. 模型独立解题
2. 综合评估：

   * 题目
   * 答案
   * 生成脚本
   * 上一轮推理过程

---

### Step 2：人工筛选

最终高质量数据通过人工审核得到。

---

## 📊 Agent 性能评估

### Step 0：生成样例

```bash
python batch_translator.py
```

每个 YAML 生成 20 道题

---

### 1. Efficiency（效率）

* Pass Rate（通过率）：log 中获取
* Debug Rounds（调试轮数）：log 中获取
* Usable Rate（可用率）：后处理后统计

---

### 2. Difficulty（难度）

```bash
python eval_script_len.py
python eval_usable_accuracy.py
```

* Script Length（脚本长度）
* Usable Accuracy（可用准确率）

---

### 3. Diversity（多样性）

```bash
python eval_diversity.py
```

---

## 📦 数据集

* 基础数据集
* 高难度数据集

---

## 🔗 参考

数据预处理与答案评估参考：
👉 [https://github.com/puzzleclone/PuzzleClone/tree/main](https://github.com/puzzleclone/PuzzleClone/tree/main)

---

## 👍 可以再优化的点（建议）

如果你打算投稿（AAAI / ICLR）：

1. pipeline 图建议拆成三块：

   * Generation
   * Debugging Loop
   * Evaluation

2. README 可以再加：

   * Example YAML
   * Failure cases
   * Benchmark 表

3. “Usable Rate”建议定义公式（审稿人会问）


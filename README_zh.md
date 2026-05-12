# MathFactory：基于多智能体 DSL 增强的数学题合成框架

<p align="center">
  <img src="https://img.shields.io/badge/License-Apache_2.0-blue.svg" alt="License">
  <img src="https://img.shields.io/badge/python-3.10%2B-blue?logo=python&logoColor=yellow" alt="Python Version">
  <a href="https://github.com/puzzleclone/PuzzleClone/stargazers">
    <img src="https://img.shields.io/github/stars/puzzleclone/PuzzleClone?style=social" alt="GitHub stars">
  </a>
</p>

<p align="center">
  <a href="README.md">English</a> | <b>简体中文</b>
</p>

<p align="center">
  <b>MathFactory</b> 是一个面向高质量数学题合成的多智能体框架，支持 DSL 生成、数据扩增、自动调试、模型复判与评估分析。
</p>

---

## 📚 目录

- [项目概述](#-项目概述)
- [Pipeline 总览](#-pipeline-总览)
- [Agent 运行](#-agent-运行)
- [模型调用说明](#-模型调用说明)
- [后处理阶段](#-后处理阶段)
- [Result](#-result)
- [Agent 性能评估](#-agent-性能评估)
- [数据集](#-数据集)
- [参考](#-参考)

---

## ✨ 项目概述

MathFactory 是一个基于多智能体（Multi-Agent）的数学题合成框架。它利用 DSL（Domain-Specific Language，领域专用语言）自动生成高质量数学问题，并集成了从生成、编码、扩增、调试、验证到评估的完整流程。

框架不仅关注题目的正确性与可验证性，也强调通过数据扩增增强样本的逻辑复杂度、场景多样性与推理链条丰富度，从而构建更具挑战性的数学与逻辑推理数据。

### 核心能力

| 能力 | 说明 |
|---|---|
| 🧠 多智能体协作 | 通过不同 Agent 分工完成题目构造、DSL 编写、代码生成、调试与验证 |
| 🧩 DSL 驱动生成 | 使用领域专用语言提升数学题生成的可控性、可复现性与可验证性 |
| 🌱 数据扩增 | 在保持答案可验证的前提下，对变量、约束、叙事场景和推理路径进行扩展，生成更复杂、更丰富的题目变体 |
| 🧮 逻辑复杂化 | 通过条件组合、约束扰动、多步推理和难度分层，让数据覆盖更复杂的逻辑关系与更长的推理链 |
| 🌍 场景多样化 | 将抽象数学结构映射到计数、排程、分配、路径、资源规划等不同场景，提升题目表达的多样性 |
| 🛠️ 自动调试 | 支持多轮 Debug，自动修复生成脚本中的错误 |
| 🔍 模型复判 | 通过模型独立解题与综合评估筛选高质量样本 |
| 📊 多维评估 | 覆盖效率、难度、多样性与可用准确率等指标 |

### 数据扩增策略

| 扩增方向 | 目标 | 示例 |
|---|---|---|
| 逻辑结构扩展 | 增加约束链条与推理层级 | 从单条件推理扩展到多条件联合约束 |
| 场景迁移 | 提升题目背景表达的丰富度 | 将抽象数学关系迁移到计数、排程、分配、路径等真实或半真实场景 |
| 条件扰动 | 生成同源但不同解法或不同答案的变体 | 调整变量范围、边界条件、限制关系或目标函数 |
| 难度分层 | 构建从基础到高挑战度的数据梯度 | 控制变量数量、约束数量、搜索空间与推理步数 |
| 多样性控制 | 降低同质化样本比例 | 通过模板重写、语义替换和约束重组增强样本差异 |

---

## 🧠 Pipeline 总览

<p align="center">
  <img src="Fig/pipeline.png" alt="MathFactory Pipeline" width="90%">
</p>

---

## 🚀 Agent 运行

<table>
  <thead>
    <tr>
      <th>运行模式</th>
      <th>执行命令</th>
      <th>流程阶段</th>
      <th>输出内容</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>全流程运行</td>
      <td><code>bash run_agent_full_stage.bash</code></td>
      <td>覆盖题目构造、DSL 编写、编码、数据扩增、调试与验证等完整流程</td>
      <td rowspan="2">成功生成的 YAML 数量<br>成功 ID 列表<br>平均 Debug 轮数</td>
    </tr>
    <tr>
      <td>精简流程运行（2 阶段）</td>
      <td><code>bash run_agent_2_stage.bash</code></td>
      <td>仅保留 Coding（编码）与 Debugging（调试）两个核心阶段</td>
    </tr>
  </tbody>
</table>

---

## 🤖 模型调用说明

| 调用方式 | 接口 / 模型 | 配置要求 | 适用场景 |
|---|---|---|---|
| 本地 API（默认） | `http://<你的IP>:6667/model` | 无需 API Key，可直接接入统一 `_call_model` 接口 | 适合本地私有化部署、批量生成与稳定实验 |
| 外部 API（可选） | DeepSeek、GPT-5、其他兼容式外部模型接口 | 需要配置对应的 App ID 与 Secret | 适合对比不同模型能力或调用更强推理模型 |

### 调用特性

| 特性 | 说明 |
|---|---|
| 统一接口 | 通过 `_call_model` 封装不同模型调用方式 |
| 自动重试 | 最多重试 5 次 |
| 重试间隔 | 每次间隔 2 秒 |
| 异步调用 | 支持并发请求以提升处理效率 |
| 超时控制 | 支持对模型请求设置超时时间，避免流程阻塞 |

---

## 🔍 后处理阶段

| 阶段 | 执行方式 | 核心目标 | 说明 |
|---|---|---|---|
| Step 1：模型复判 | `python postprocessing_judge.py` | 自动判断题目质量与答案可靠性 | 包含模型独立解题与综合评估两个环节 |
| Step 1.1：模型独立解题 | 随模型复判流程自动执行 | 检验题目是否可被模型独立求解 | 让模型直接求解生成题目，观察其推理过程与答案 |
| Step 1.2：综合评估 | 随模型复判流程自动执行 | 综合判断样本是否可用 | 结合题目、答案、生成脚本与上一轮推理过程进行质量判断 |
| Step 2：人工筛选 | 人工审核 | 获得最终高质量数据 | 保证题目质量、答案可靠性与数据可用性 |

---

## 📈 Result

下表展示了不同 Backbone 与训练阶段在 PuzzleClone、逻辑基准和数学基准上的性能表现。**加粗数值**表示同一 Backbone 组内该列的最佳结果。

| Backbone | Training Stage | PC-V1 Normal | PC-V1 Hard | PC-V1 Avg. | PC-V2 Normal | PC-V2 Hard | PC-V2 Avg. | SATBench | BBEH-mini | AIME24 | AIME25 | AIME26 | AMC2023 | MATH500 | OlympiadBench | Logic & Math Avg. |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Qwen2.5-7B | Base | 16.8 | 12.1 | 14.5 | 6.6 | 4.7 | 5.7 | 51.6 | 11.3 | 13.3 | 6.7 | 6.7 | 52.5 | 75.2 | 41.0 | 32.3 |
| Qwen2.5-7B | RL (GRPO, PC-V1) | **71.0** | **61.0** | **66.0** | 12.0 | 10.6 | 11.3 | **62.0** | **17.0** | 16.7 | **13.3** | **13.3** | **65.0** | **80.0** | 44.4 | 39.0 |
| Qwen2.5-7B | RL (GRPO, PC-V2) | 24.0 | 18.6 | 21.3 | **43.7** | **38.9** | **41.3** | 60.8 | 16.1 | **23.3** | 10.0 | **13.3** | **65.0** | 79.8 | **45.2** | **39.2** |
| |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Qwen3-14B | Base | 78.6 | 67.0 | 72.8 | 36.3 | 31.1 | 33.7 | 83.4 | 32.4 | 80.0 | 66.7 | 63.3 | 92.5 | 95.8 | 70.0 | 73.0 |
| Qwen3-14B | RL (GRPO) | **79.7** | **67.8** | **73.5** | **72.4** | **65.3** | **68.9** | **84.0** | **35.2** | **83.3** | **70.0** | **80.0** | **100.0** | **96.2** | **71.4** | **77.5** |

---

## 📊 Agent 性能评估

<table>
  <thead>
    <tr>
      <th>评估阶段</th>
      <th>执行命令 / 来源</th>
      <th>指标</th>
      <th>说明</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>Step 0：生成样例</td>
      <td><code>python batch_translator.py</code></td>
      <td>样例数量</td>
      <td>每个 YAML 生成 20 道题目</td>
    </tr>
    <tr>
      <td rowspan="3">Efficiency（效率）</td>
      <td>Agent 运行日志</td>
      <td>Pass Rate（通过率）</td>
      <td>衡量 Agent 成功生成可运行 YAML 的比例</td>
    </tr>
    <tr>
      <td>Agent 运行日志</td>
      <td>Debug Rounds（调试轮数）</td>
      <td>衡量生成脚本从错误到可运行所需的平均调试轮数</td>
    </tr>
    <tr>
      <td>后处理统计</td>
      <td>Usable Rate（可用率）</td>
      <td>衡量通过后处理筛选的高质量样本比例</td>
    </tr>
    <tr>
      <td rowspan="2">Difficulty（难度）</td>
      <td><code>python eval_script_len.py</code></td>
      <td>Script Length（脚本长度）</td>
      <td>从生成脚本复杂度角度衡量题目难度</td>
    </tr>
    <tr>
      <td><code>python eval_usable_accuracy.py</code></td>
      <td>Usable Accuracy（可用准确率）</td>
      <td>从可用题目的求解准确性角度衡量样本质量</td>
    </tr>
    <tr>
      <td rowspan="2">Diversity（多样性）</td>
      <td><code>python eval_diversity.py</code></td>
      <td>self-BLEU</td>
      <td>衡量生成题目之间的文本相似度</td>
    </tr>
    <tr>
      <td><code>python eval_diversity.py</code></td>
      <td>Average Pairwise Similarity（APS）</td>
      <td>衡量生成样本的平均两两相似度</td>
    </tr>
  </tbody>
</table>

---

## 📦 数据集

| 数据集 | 路径 |
|---|---|
| 基础数据集 | `./data` |
| 高难度数据集 | `./data/Highly_challenging_dataset` |

---

## 🔗 参考

数据预处理与答案评估参考：

👉 [PuzzleClone GitHub Repository](https://github.com/puzzleclone/PuzzleClone/tree/main)

如果在你的研究中使用了本项目或涉及的相关技术，请引用以下文献：

```bibtex
@article{xiong2025puzzleclone,
  title={PuzzleClone: An SMT-Powered Framework for Synthesizing Verifiable Data},
  author={Xiong, Kai and Huang, Yanwei and Zhang, Rongjunchen and Chen, Kun and Wu, Haipang},
  journal={arXiv preprint arXiv:2508.15180},
  year={2025}
}
```

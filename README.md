# MathFactory: A Multi-Agent DSL-Enhanced Framework for Mathematical Problem Synthesis

<p align="center">
  <img src="https://img.shields.io/badge/License-Apache_2.0-blue.svg" alt="License">
  <img src="https://img.shields.io/badge/python-3.10%2B-blue?logo=python&logoColor=yellow" alt="Python Version">
  <a href="https://github.com/puzzleclone/PuzzleClone/stargazers">
    <img src="https://img.shields.io/github/stars/puzzleclone/PuzzleClone?style=social" alt="GitHub stars">
  </a>
</p>

<p align="center">
  <b>English</b> | <a href="README_zh.md">简体中文</a>
</p>

<p align="center">
  <b>MathFactory</b> is a multi-agent framework for high-quality mathematical problem synthesis, supporting DSL generation, data augmentation, automatic debugging, model-based re-judging, and evaluation analysis.
</p>

---

## 📚 Table of Contents

- [Overview](#-overview)
- [Pipeline Overview](#-pipeline-overview)
- [Agent Execution](#-agent-execution)
- [Model Calling Instructions](#-model-calling-instructions)
- [Post-processing Stage](#-post-processing-stage)
- [Result](#-result)
- [Agent Performance Evaluation](#-agent-performance-evaluation)
- [Dataset](#-dataset)
- [References](#-references)

---

## ✨ Overview

MathFactory is a multi-agent framework for mathematical problem synthesis. It uses DSLs (Domain-Specific Languages) to automatically generate high-quality mathematical problems and integrates a complete workflow from generation, coding, augmentation, debugging, and verification to evaluation.

The framework focuses not only on correctness and verifiability, but also on improving logical complexity, scenario diversity, and reasoning-chain richness through data augmentation, thereby constructing more challenging mathematical and logical reasoning data.

### Core Capabilities

| Capability | Description |
|---|---|
| 🧠 Multi-agent Collaboration | Different agents collaborate to complete problem construction, DSL writing, code generation, debugging, and verification |
| 🧩 DSL-driven Generation | Domain-specific languages improve controllability, reproducibility, and verifiability in mathematical problem generation |
| 🌱 Data Augmentation | Expands variables, constraints, narrative scenarios, and reasoning paths while keeping answers verifiable, generating more complex and diverse problem variants |
| 🧮 Logic Complexification | Uses condition composition, constraint perturbation, multi-step reasoning, and difficulty stratification to cover more complex logical relations and longer reasoning chains |
| 🌍 Scenario Diversification | Maps abstract mathematical structures to scenarios such as counting, scheduling, allocation, routing, and resource planning to improve expression diversity |
| 🛠️ Automatic Debugging | Supports multi-round debugging and automatically fixes errors in generated scripts |
| 🔍 Model-based Re-judging | Filters high-quality samples through independent model solving and comprehensive evaluation |
| 📊 Multi-dimensional Evaluation | Covers efficiency, difficulty, diversity, and usable accuracy metrics |

### Data Augmentation Strategy

| Augmentation Direction | Goal | Example |
|---|---|---|
| Logical Structure Expansion | Increase constraint chains and reasoning levels | Expand from single-condition reasoning to multi-condition joint constraints |
| Scenario Transfer | Improve the richness of problem contexts | Transfer abstract mathematical relations to realistic or semi-realistic scenarios such as counting, scheduling, allocation, and routing |
| Condition Perturbation | Generate variants from the same source with different solution paths or answers | Adjust variable ranges, boundary conditions, constraints, or objective functions |
| Difficulty Stratification | Build a data gradient from basic to highly challenging problems | Control the number of variables, constraints, search-space size, and reasoning steps |
| Diversity Control | Reduce the proportion of homogeneous samples | Enhance sample differences through template rewriting, semantic substitution, and constraint recombination |

---

## 🧠 Pipeline Overview

<p align="center">
  <img src="Fig/pipeline.png" alt="MathFactory Pipeline" width="90%">
</p>

---

## 🚀 Agent Execution

<table>
  <thead>
    <tr>
      <th>Execution Mode</th>
      <th>Command</th>
      <th>Pipeline Stages</th>
      <th>Outputs</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>Full Pipeline</td>
      <td><code>bash run_agent_full_stage.bash</code></td>
      <td>Covers the complete workflow, including problem construction, DSL writing, coding, data augmentation, debugging, and verification</td>
      <td rowspan="2">Number of successfully generated YAML files<br>List of successful IDs<br>Average number of debug rounds</td>
    </tr>
    <tr>
      <td>Simplified Pipeline (2-stage)</td>
      <td><code>bash run_agent_2_stage.bash</code></td>
      <td>Keeps only the two core stages: Coding and Debugging</td>
    </tr>
  </tbody>
</table>

---

## 🤖 Model Calling Instructions

| Calling Method | API / Model | Configuration Requirements | Use Cases |
|---|---|---|---|
| Local API (Default) | `http://<your-ip>:6667/model` | No API key required; can be directly connected to the unified `_call_model` interface | Suitable for local private deployment, batch generation, and stable experiments |
| External API (Optional) | DeepSeek, GPT-5, and other compatible external model APIs | Requires the corresponding App ID and Secret | Suitable for comparing different model capabilities or using stronger reasoning models |

### Calling Features

| Feature | Description |
|---|---|
| Unified Interface | Encapsulates different model calling methods through `_call_model` |
| Automatic Retry | Retries up to 5 times |
| Retry Interval | Waits 2 seconds between retries |
| Asynchronous Calling | Supports concurrent requests to improve processing efficiency |
| Timeout Control | Supports request timeout settings to avoid pipeline blocking |

---

## 🔍 Post-processing Stage

| Stage | Execution Method | Core Objective | Description |
|---|---|---|---|
| Step 1: Model-based Re-judging | `python postprocessing_judge.py` | Automatically judge problem quality and answer reliability | Includes independent model solving and comprehensive evaluation |
| Step 1.1: Independent Model Solving | Automatically executed within the re-judging workflow | Verify whether the problem can be independently solved by the model | The model directly solves the generated problem, and its reasoning process and answer are inspected |
| Step 1.2: Comprehensive Evaluation | Automatically executed within the re-judging workflow | Comprehensively determine whether the sample is usable | Combines the problem, answer, generated script, and previous reasoning process for quality judgment |
| Step 2: Human Filtering | Manual review | Obtain the final high-quality data | Ensures problem quality, answer reliability, and data usability |

---

## 📈 Result

The following table reports the performance of different backbones and training stages on PuzzleClone, logic benchmarks, and mathematical benchmarks. **Bold** values indicate the best result within each backbone group for each column.

| Backbone | Training Stage | PC-V1 Normal | PC-V1 Hard | PC-V1 Avg. | PC-V2 Normal | PC-V2 Hard | PC-V2 Avg. | SATBench | BBEH-mini | AIME24 | AIME25 | AIME26 | AMC2023 | MATH500 | OlympiadBench | Logic & Math Avg. |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Qwen2.5-7B | Base | 16.8 | 12.1 | 14.5 | 6.6 | 4.7 | 5.7 | 51.6 | 11.3 | 13.3 | 6.7 | 6.7 | 52.5 | 75.2 | 41.0 | 32.3 |
| Qwen2.5-7B | RL (GRPO, PC-V1) | **71.0** | **61.0** | **66.0** | 12.0 | 10.6 | 11.3 | **62.0** | **17.0** | 16.7 | **13.3** | **13.3** | **65.0** | **80.0** | 44.4 | 39.0 |
| Qwen2.5-7B | RL (GRPO, PC-V2) | 24.0 | 18.6 | 21.3 | **43.7** | **38.9** | **41.3** | 60.8 | 16.1 | **23.3** | 10.0 | **13.3** | **65.0** | 79.8 | **45.2** | **39.2** |
| |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Qwen3-14B | Base | 78.6 | 67.0 | 72.8 | 36.3 | 31.1 | 33.7 | 83.4 | 32.4 | 80.0 | 66.7 | 63.3 | 92.5 | 95.8 | 70.0 | 73.0 |
| Qwen3-14B | RL (GRPO) | **79.7** | **67.8** | **73.5** | **72.4** | **65.3** | **68.9** | **84.0** | **35.2** | **83.3** | **70.0** | **80.0** | **100.0** | **96.2** | **71.4** | **77.5** |

---

## 📊 Agent Performance Evaluation

<table>
  <thead>
    <tr>
      <th>Evaluation Stage</th>
      <th>Command / Source</th>
      <th>Metric</th>
      <th>Description</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>Step 0: Sample Generation</td>
      <td><code>python batch_translator.py</code></td>
      <td>Number of Samples</td>
      <td>Generate 20 problems for each YAML file</td>
    </tr>
    <tr>
      <td rowspan="3">Efficiency</td>
      <td>Agent execution logs</td>
      <td>Pass Rate</td>
      <td>Measures the proportion of runnable YAML files successfully generated by the agent</td>
    </tr>
    <tr>
      <td>Agent execution logs</td>
      <td>Debug Rounds</td>
      <td>Measures the average number of debugging rounds required for a generated script to become runnable</td>
    </tr>
    <tr>
      <td>Post-processing statistics</td>
      <td>Usable Rate</td>
      <td>Measures the proportion of high-quality samples that pass post-processing filtering</td>
    </tr>
    <tr>
      <td rowspan="2">Difficulty</td>
      <td><code>python eval_script_len.py</code></td>
      <td>Script Length</td>
      <td>Measures problem difficulty from the perspective of generated script complexity</td>
    </tr>
    <tr>
      <td><code>python eval_usable_accuracy.py</code></td>
      <td>Usable Accuracy</td>
      <td>Measures sample quality from the perspective of solving accuracy on usable problems</td>
    </tr>
    <tr>
      <td rowspan="2">Diversity</td>
      <td><code>python eval_diversity.py</code></td>
      <td>self-BLEU</td>
      <td>Measures textual similarity among generated problems</td>
    </tr>
    <tr>
      <td><code>python eval_diversity.py</code></td>
      <td>Average Pairwise Similarity (APS)</td>
      <td>Measures the average pairwise similarity among generated samples</td>
    </tr>
  </tbody>
</table>

---

## 📦 Dataset

| Dataset | Path |
|---|---|
| Base Dataset | `./data` |
| Highly Challenging Dataset | `./data/Highly_challenging_dataset` |

---

## 🔗 References

Data preprocessing and answer evaluation refer to:

👉 [PuzzleClone GitHub Repository](https://github.com/puzzleclone/PuzzleClone/tree/main)

If you use this project or related techniques in your research, please cite the following paper:

```bibtex
@article{xiong2025puzzleclone,
  title={PuzzleClone: An SMT-Powered Framework for Synthesizing Verifiable Data},
  author={Xiong, Kai and Huang, Yanwei and Zhang, Rongjunchen and Chen, Kun and Wu, Haipang},
  journal={arXiv preprint arXiv:2508.15180},
  year={2025}
}
```

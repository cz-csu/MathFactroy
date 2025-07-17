### Puzzle Clone

假设有一个推理题：

```
在 7 个毕业生 J、K、L、M、N、P 和 Q 中，将选派 4 人参加毕业典礼。
选派必须满足以下条件：
J 和 K 至少选派一个，但不能都选派。
N 和 P 至少选派一个，但不能都选派。
除非选派 L，否则不能选派 N。
除非选派 K，否则不能选派 Q。
以下哪项可以是符合条件的人选？
A.J、K、M、P
B.J、L、N、Q
C.J、M、N、Q
D.K、M、P、Q
E.L、M、N、P

被选派的人中一定包括：
A.K 或 Q 或二者都被选派。
B.L 或 M 或二者都被选派
C.N 或 M 或二者都被选派
D.N 或 Q 或二者都被选派
E.P 或 Q 或二者都被选派

以下哪两个人不可能被同时选派？
A.J 和 N
B.J 和 Q
C.K 和 L
D.K 和 N
E.N 和 Q

answer: D, B, B
```

对这个推理题进行拓展衍生，生成多个类似的推理题，具体思路为：将给定的题目视作种子问题，进行解析、拆解，形成一个模板问题，这个模板问题包含动态的模板变量和固定的文本描述内容。然后通过这个模板问题随机各种变量取值，再结合固定的文本描述得到新的衍生问题。同时通过模板问题生成能够用用 z3-solver 求解的具体代码，再调用该代码判断是否存在解，若存在解则作为选项之一，同时再生成诺干错误解作为其他选项，共同组成问题的全部选项。最后生成新的逻辑推理题（包含正确答案）。
将这个模板问题定义为一种语法规范，以上述推理题为例，其结构为：

```json
{
  "defined_vars": {
    "p_num": {
      "type": "int",
      "domain": "[5, 10]"
    },
    "sub_num": {
      "type": "int",
      "domain": "[p_num // 2, p_num // 1.5]"
    }
  },
  "derived_vars": {
    "names": "generate_letters(p_num)",
    "name_desc": "'、'.join(names)"
  },
  "defined_symbols": {
    "events": {
      "init": ["names"],
      "type": "Bool",
      "desc": "{_names}被选派参加了"
    }
  },
  "base_conditions": {
    "base": {
      "formula": "gen_event_count_condition(events, 'equal', sub_num)",
      "desc": "将选派{sub_num}个人参加毕业典礼"
    }
  },
  "extra_conditions": {
    "extra1": {
      "domain": "[1, 3]",
      "init": ["events"],
      "amount": ["2"],
      "formula": "gen_event_count_condition(_sym[0], 'equal', 1)",
      "desc": "{get_p(_sym[0][0], 'names')}和{get_p(_sym[0][1], 'names')}至少选派一个，但不能都选派。"
    },
    "extra2": {
      "domain": "[1, 3]",
      "init": ["events"],
      "amount": ["2"],
      "formula": "Implies(_sym[0][1], _sym[0][0])",
      "desc": "除非选派{get_p(_sym[0][0], 'names')}，否则不能选派{get_p(_sym[0][1], 'names')}。"
    }
  },
  "query": {
    "q1": {
      "desc": "以下哪项可以是符合条件的人选？",
      "opt_num": 5,
      "init": ["events"],
      "amount": ["sub_num"],
      "cond": "any",
      "opt_formula": "sum([get_value(_model, _opt[0][i]) for i in range(sub_num)]) == sub_num",
      "opt_text": "{'、'.join(get_p(_opt[0], 'names'))}"
    },
    "q2": {
      "desc": "被选派的人中一定包括：",
      "opt_num": 4,
      "init": ["events"],
      "amount": ["2"],
      "cond": "all",
      "opt_formula": "sum([get_value(_model, _opt[0][i]) for i in range(2)]) >= 1",
      "opt_text": "{get_p(_opt[0][0], 'names')}或{get_p(_opt[0][1], 'names')}或二者都被选派。"
    },
    "q3": {
      "desc": "以下哪两个人不可能被同时选派？",
      "opt_num": 5,
      "init": ["events"],
      "amount": ["2"],
      "cond": "all",
      "opt_formula": "sum([get_value(_model, _opt[0][i]) for i in range(2)]) <= 1",
      "opt_text": "{get_p(_opt[0][0], 'names')}和{get_p(_opt[0][1], 'names')}"
    }
  },
  "desc": "在{p_num}个毕业生{name_desc}中，{base}。选派必须满足以下条件：\n{extra1}\n{extra2}\n{query}\n"
}
```

其中，

- defined_vars: 声明定义的需要随机初始化的变量，例如：`p_num`表示毕业生的总数，为一种 int 型变量，`domain`表示其随机化的范围为 5-12；`sub_num`表示要从这`p_num`个毕业生中选派参加毕业典礼的人数，其随机化的范围为[p_num//2, p_num//1.5]，其中 p_num 表示 `p_num` 随机化后的具体值。
- derived_vars: 声明定义的衍生变量，这些变量不需要随机化，而是根据已有的信息构建。例如：`names`表示毕业生的姓名，返回 p_num 个人的名字；`name_desc`则是基于`names`的值通过顿号连接为一个字符串，如：J、K、L、M、N、P、Q
- defined*symbols: 在 z3 中要定义的符号变量，如 `events`表示所有毕业生是否被选派参加毕业典礼的事件。其中`init`表示`events`的初始化方式，是一个数组，数组元素的个数表示为事件的维度，例子中使用['names']构建`events`，即一个长度为 `p_num` 的 Bool（在 type 中声明了）事件。若转换成 z3 代码则为：`events = {(i): Bool(f'x*{i}') for i in names}`。这种方式也可以生成多维事件，例如当`init`为'[students, groups]'，转换成 z3 代码则为：`events = {(i, j): Bool(f'x*{i}*{j}') for i in students for j in groups}`
- base_conditions：基础约束条件，其中的每个约束条件都只能存在一个。基础约束条件还可以作为生成错误选项需要满足的条件。其中`base`的约束公式"formula"为: 'gen_event_count_condition(events, "equal", sub_num)', 其中 gen_event_count_condition 是内置算子，返回事件数组中最多/最少/恰好有 num 个事件为真的条件。`base`约束公式的具体含义为：在 events 数组中只能有 sub_num 个事件为真，符合表达了选派 sub_num 个人参加毕业典礼的语义。
- extra_conditions: 额外约束条件，其中的每一个约束条件可以随机化生成多个，同样用`domain`来控制随机化的数量，`init`是一个数组，表示每个条件中选取的随机事件的来源，`amount`是一个与`init`长度相同的数组，表示从每个来源各随机选取多少个事件，例如此处为每次仅从`events`中选取`2`个，缺省时默认为各选取 1 个；`formula`描述如何将随机选取的事件转换为 z3 条件约束，可选取内置算子或自定义算子，例如此处`extra1`调用的`gen_event_count_condition(_sym[0], 'equal', 1)`为内置算子，其中`_sym`为内置关键字（二维数组），表示从每个事件来源选取出的事件，如`_sym[0]`即从`init[0]`选取的事件，后两个参数分别描述对事件的约束，如该算子表达的约束是：每次选取的`2`个事件中值为真的事件个数等于`1`。`desc`描述如何将随机选取的事件转换为字符串形式的问题描述，格式同 Python 中的`f"..."`字符串；例如，这里`extra1`表达的描述为"[事件 1 对应的人]和[事件 2 对应的人]至少选取一个"，其中`get_p`算子为内置算子，用于获取事件对应的初始化参数。
- query: 声明提问方式，分为问答题（必须声明`ans_formula`和`ans_text`域）和选择题（不声明`ans_formula`和`ans_text`域）。其中，`desc`表示提问，`opt_num`表示选项个数（仅选择题使用，包含 1 个正确选项和若干个错误选项）；选择题的选项采用随机化方式生成，`init`表示随机事件来源，`amount`表示从每个事件来源随机的事件数量；`filter_criteria`描述对随机化后的事件组合的衡量准则，为一函数型字符串，缺省时默认为`"lambda e: _model[e] == True"`（`_model`为内置关键字，指代问题的解）；`cond`、`opt_formula`描述根据衡量结果如何判断选项是否正确，`cond`可为`any`或`all`，表示前面的判断结果须在原始问题的所有解中成立（`all`）还是仅在任意一组解中成立即可（`any`）；例如，`q2`的判断逻辑为：每个选项从`events`随机选取`2`个事件，若这些事件满足在所有解中，都至少有为`1`个事件为真，则该选项是正确项，否则为错误项。`opt_text`描述如何将随机选取的事件转换为字符串形式的选项描述，格式同 Python 中的`f"..."`字符串。
- desc: 声明问题的文字模板。其中{base}、{extra1}、{extra2}、{query}分别会调用声明的"desc"进行拼接（{query}还会再拼接"opt_text"，如果有的话）。

## 运行方法
`python translator.py [-d DEPLOY] [-t TEST] [-n NUM] [-c] [-o OUTPUT] [-g CONFIG] [-u USE_SPEC_VARS]`

参数解释：
- `-d` 为生产模式，后接作为输入的DSL的路径
- `-t` 为测试模式，后接作为输入的DSL的路径；此模式下将会在根目录下生成`output.py`（造题的源程序），`output_val.py`（造出的题目的验证程序），`config.json`（造出的题的配置文件）用于调试（注：必须声明`-d`和`-t`其中的一种）
- `-n` 用于控制生成题目的数量，后接数字，默认`-d`模式下为1000，`-t`模式下为1
- `-c` 用于控制遇到无解/运行错误时是否不进行退出，`-d`模式下默认启用（即不退出）
- `-o` 后接输出文件名（默认在输入文件的目录下生成output.json）
- `-g` 后接配置（或造好的数据，其中含有配置信息）文件路径，用于生成指定配置的题目
- `-u`/`--use-spec-vars` 后接更换题面时需要强制使用spec中生成方法的变量

例如：
测试时可以使用
```
python translator.py -t cases/sat1/spec.json
```
生产题目时可以使用
```
python translator.py -d cases/sat1/spec.json -o data.jsonl
```
用已有数据生成新题面时可以使用
```
python translator.py -d cases/sat1/new_spec.json -g old_data.jsonl -o new_data.jsonl
```


## API 文档 自动生成

`pip install sphinx sphinx-autobuild sphinx-rtd-theme`

`sphinx-quickstart docs`

更新生效：

`cd docs`

`sphinx-apidoc -o source ../../smt-master "../../smt-master/test*" "../../smt-master/output*"`

`make clean && make html`

运行：

`cd build/html`

`python -m http.server 8001`

文档将会运行在`http://localhost:8001`。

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

我现在想对这个推理题进行拓展衍生，生成多个类似的推理题，具体思路为：将给定的题目视作种子问题，进行解析、拆解，形成一个模板问题，这个模板问题包含动态的模板变量和固定的文本描述内容。然后通过这个模板问题随机各种变量取值，再结合固定的文本描述得到新的衍生问题。同时通过模板问题生成能够用用 z3-solver 求解的具体代码，再调用该代码判断是否存在解，若存在解则作为选项之一，同时再生成诺干错误解作为其他选项，共同组成问题的全部选项。最后生成新的逻辑推理题（包含正确答案）。
我想对这个模板问题定义为一种语法规范，以上述推理题为例，其结构为：

```json
puzzle_template = {
    "defined_vars": {
        "p_num": {
            "type": "int",
            "domain": '[5, 12]'
        },
        "sub_num": {
            "type": "int",
            "domain": '[{p_num}//2, {p_num}//1.5]'
        }
    },
    "custom_operator": {
        "generate_letters": 'lambda n: string.ascii_uppercase[:n]'
    },
    "derived_vars": {
        "names": 'generate_letters({p_num})',
        "name_desc": "'、'.join({names})",
    },
    "symbols": {
        "events": {
            "init": '[{names}]',
            "type": "Bool"
        }
    },
    "base_conditions": {
        "base": {
            "formula": 'gen_event_count_condition(events, "equal", {sub_num})',
            "desc": '将选派{sub_num}个人参加毕业典礼'
        }
    },
    "extra_conditions": {
        "extra1": {
            "domain": '[1, 3]',
            "pool_vals": "choose(events, 2, {extra1_num})",
            "formula": 'gen_event_count_condition({p}, "equal", 1)',
            "desc": '{p[0]}和{p[1]}至少选派一个，但不能都选派。',
        },
        "extra2": {
            "domain": '[1, 3]',
            "pool_vals": "choose(events, 2, {extra2_num})",
            "formula": 'Implies({p[0]}, {p[1]})',
            "desc": '除非选派{p[1]}，否则不能选派{p[0]}。',
        }
    },
    "query": {
        "q1": {
            "desc": "以下哪项可以是符合条件的人选？",
            "opt_num": 5,
            "opt_formula": "get_required_non_solutions(solutions, base_conditions, opt_num-1)",
            "opt_text": "{'、'.join(q1_opt)}",
        },
        "q2": {
            "desc": "被选派的人中一定包括：",
            "opt_formula": 'find_required_event_groups(events, solutions, fact = "least", event_num = 2, true_num = 1)',
            "opt_text": "{q2_opt[0]}或{q2_opt[1]}或二者都被选派。",
            "opt_num": 4
        },
        "q3": {
            "desc": "以下哪两个人不可能被同时选派？",
            "opt_formula": 'find_required_event_groups(events, solutions, fact = "most", event_num = 2, true_num = 1)',
            "opt_text": "{q3_opt[0]}和{q3_opt[1]}",
            "opt_num": 5
        }
    },
    "desc": "在{p_num}个毕业生{name_desc}中，{base}。选派必须满足以下条件：{extra1}{extra2}。{query}"
}
```

其中，

- defined_vars: 声明定义的需要随机初始化的变量，例如：`p_num`表示毕业生的总数，为一种 int 型变量，`domain`表示其随机化的范围为 5-12；`sub_num`表示要从这`p_num`个毕业生中选派参加毕业典礼的人数，其随机化的范围为[{p_num}//2, {p_num}//1.5]，其中{p_num} 表示 `p_num` 随机化后的具体值。
- custom_operator: 声明自定义算子，如`generate_letters`算子的功能为：传入 n（人数）返回 n 个人的名字
- derived_vars: 声明定义的衍生变量，这些变量不需要随机化，而是根据已有的信息构建。例如：`names`表示毕业生的姓名，返回{p_num}个人的名字；`name_desc`则是基于`names`的值通过顿号连接为一个字符串，如：J、K、L、M、N、P、Q
- symbols: 在 z3 中要定义的符号变量，如 `events`表示所有毕业生是否被选派参加毕业典礼的事件。其中`init`表示`events`的初始化方式，是一个数组，数组元素的个数表示为事件的维度，例子中使用'[{names}]'构建`events`，即一个长度为 `p_num` 的 Bool（在 type 中声明了）事件。若转换成 z3 代码则为：`events = {(i): Bool(f'x_{i}') for i in names}`。这种方式也可以生成多维事件，例如当`init`为'[{students}, {groups}]'，转换成 z3 代码则为：`events = {(i, j): Bool(f'x_{i}_{j}') for i in students for j in groups}`
- base_conditions：基础约束条件，其中的每个约束条件都只能存在一个。基础约束条件还可以作为生成错误选项需要满足的条件。其中`base`的约束公式"formula"为: 'gen_event_count_condition(events, "equal", {sub_num})', 其中 gen_event_count_condition 是内置算子，返回事件数组中最多/最少/恰好有 num 个事件为真的条件。`base`约束公式的具体含义为：在 events 数组中只能有{sub_num}个事件为真，符合表达了选派{sub_num}个人参加毕业典礼的语义。
- extra_conditions: 额外约束条件，其中的每一个约束条件可以随机化生成多个，同样用`domain`来控制随机化的数量，确定随机化后，具体的数量值存储在{extra1_num}中。`pool_vals`表示随机化这些约束条件时，需要用到哪些辅助值，表达式"choose(events, 2, {extra1_num})" 中的 choose 也为内置算子，表示从 events 事件中随机选取 2 个事件，共选择 {extra1_num} 组，且这些事件不会重合（这样可以防止第一个约束事件的变量与第二个约束事件的变量取值完全相同，从而造成重复约束），每一组的值存放在{p}内。
- query: 声明提问方式（以及选项，注：有些题型可以直接问，不需要选项，因此"opt_formula"、"opt_text"、"opt_num" 都是可选的）。例如，`q1`表示
  "以下哪项可以是符合条件的人选？"，是一个有选项的提问方式；"opt_num": 5 表示有 5 个选项；其选项的生成公式`opt_formula`为："get_required_non_solutions(solutions, base_conditions, opt_num-1)"，其中 get_required_non_solutions(solutions, conditions = [], num = 3)是内置算子，功能为找出满足条件（conditions）的 num 个不为 solutions 的非可行解，用于做非正确选项。返回结果为一个数组，该数组包含一个随机选取的正确解和 num 个非可行解。"opt_text"表示如何利用 {q1_opt}（表示为每一个选项的数据，即选项生成公式返回数组中的每一个元素）构造选项描述文本。
- desc: 声明问题的文字模板。其中{base}、{extra1}、{extra2}、{query}分别会调用声明的"desc"进行拼接（{query}还会再拼接"opt_text"，如果有的话）。

上述的语法规范只是一个初步构想，有很多我自己也不确定的点，比如'"domain": [{p_num}//2, {p_num}//1.5]'是否可以直接写成：'"domain": [p_num//2, p_num//1.5]'。你是否有一些修改建议呢（不局限于我提出来的疑问）？

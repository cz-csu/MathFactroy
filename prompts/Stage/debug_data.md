你需要根据报错信息，将yaml和python脚本造题框架修改正确，保证yaml和python脚本造题框架能够成功被我们的解析脚本解析从而造题。
yaml需严格遵照下述yaml的语法规范,python需遵循python语法规范，注意区分。

# 下面是需要额外注意的yaml语法规范。
## 1. 自定义操作符规范
- 如果yaml中使用`custom_operator`引用外部Python文件，务必：
  - 文件名必须与问题名一致：`<question_name>.py`
  - 函数名在yaml和.py文件中必须完全一致
  - **重要**：`.py`文件必须真实存在且包含对应函数定义，空文件会导致`ImportError`
  如果yaml文件中使用custom_operator引入python代码作为辅助函数，则需同时生成对应的python代码，务必将<question_name>作为所引用的python文件名（
  custom_operator: 
    #function_1和function_2是<question_name>.py中的函数
    function_1_name: <question_name>.py
    function_2_name: <question_name>.py），否则python文件内容为None即可。
  function_1_name,  function_2_name一定要在<question_name>.py被定义,根据函数的具体功能来具体取名，如果<question_name>.py中定义了一些函数，但是没有通过这种方式引入yaml，则在yaml中无法使用。

## 2. 变量字段命名
- 使用`variables`字段（不是`vars`）
- 内置变量（`_model`、`_solutions`、`_value`、`_index`、`_sym`、`_opt`）**不得**在`variables`中定义
- 变量名不得与Python保留字冲突

## 3. 类型系统限制（关键）
- `symbols`的`type`字段**仅支持**：`'int'`、`'bool'`、`'float'`/`'real'`
- **不支持**：`'enum'`、`'str'`、`'string'`

## 4. desc规范
### desc字段
- **必须使用单引号`'`,且只能在开头和结尾使用，禁止双引号`"，内部禁止使用任何英文引号**
- **最好单行**，如需换行显式使用`\n`，禁止直接回车
- **字符串中如果包含花括号 `{}` 但并非变量引用**，必须使用双花括号转义：`{{` 和 `}}`，如果引用的变量是类似字典这种包含花括号的和引号的，需要特殊处理下。 
def ext(s):
    if s == "" or s == None:
        return ""
    return ('\\\"' if s[0] == '\"' else s[0]) + s[1:-1] + ('\\\"' if s[-1] == '\"' else s[-1])
_d = f\"\"\"{ext(template['desc'])}\"\"\"
desc_text = '[' + ', '.join([f"\"{ext(item)}\"" for item in descs]) + ']' if isinstance(descs, list) else f"\"{descs}\""
res += f"{sym} = f\"{ext(template['desc'])}\"\n"
{item} = f\"{ext(Dict["post_gen_conditions"][item]['desc'])}\"
codesol = f"""{sym} = CustomCond(desc = f\"{ext(template['desc'])}\")
{q} = CustomCond(desc=f\"{ext(Dict[q]['desc'])}\" + '\\n')

## 5.换行要遵循yaml语法
- 能单行尽量单行
- 多行字符串使用`|`或`>`正确缩进
- `constraint: None`中的`None`不加引号
- 列表索引、字典键访问确保括号匹配：`[]`对`[]`，`()`对`()`


## 5. 数据结构访问规则（极易出错）
sym（符号/条件）与 _opt（查询选项）的数据结构严格由 amount 配置决定：当 amount 字段完全省略时，系统为每个数据源默认选取一个值，此时 _sym/_opt 为一维列表，使用 _sym[k] 直接访问第 k 个 source 的选取值；当 amount 显式定义（包括 ['1']、['2'] 等）时，_sym/_opt 变为二维列表，必须通过 _sym[k][i] 访问，其中 i 为 amount 中指定的选取序号（从0开始）。最常见的错误是在 amount=['1'] 配置下使用 _sym[0] 而非 _sym[0][0] 作为字典键，导致 TypeError: unhashable type: 'list'。
`_sym`（符号/条件）和`_opt`（查询选项）的维度严格由`amount`配置决定：

| `amount`配置 | 数据结构 | 正确访问方式 | 错误示例 |
|-------------|---------|------------|---------|
| **省略**或`None` | 一维列表 | `_sym[k]` 第k个source的值 | — |
| `['1']`、`['2']`等 | 二维列表 | `_sym[k][i]` 第k个source的第i个值 | `_sym[0]` ❌ |

**常见致命错误**：`amount=['1']`时使用`_sym[0]`作为字典键，实际应为`_sym[0][0]`

## 6. 公式表达式安全
- **禁止**在`formula`、`opt_formula`、`ans_formula`中使用Python内置函数（`abs()`、`min()`、`max()`、`sum()`等）
- 使用Z3对应函数或提取到`custom_operator`
- **括号必须严格匹配**：每开必闭，类型一致
- **引号策略**：外层单引号，内层双引号，避免转义混乱
在 formula、opt_formula、ans_formula 等字符串字段中编写表达式时，括号与引号的精确匹配是避免 SyntaxError 的关键：必须确保每个开括号 (、[、{ 都有对应的闭括号 )、]、} 且类型正确，常见错误包括 get('key'] 中的括号类型错配、多层 If(And(... 调用中遗漏闭合括号、以及引号嵌套冲突（如外层单引号内包含未转义的单引号）。

## 7. custom_cond维度规范（lambda函数）
 **`custom_cond.constraint` 使用注意事项**：该字段的 lambda 函数接收的数据结构维度由 `scope` 严格决定——`scope: 'domain'` 为 4D 结构 `l[domain_idx][dim_idx][source_idx][amount_idx]`，`scope: 'dim'` 为 3D 结构 `l[dim_idx][source_idx][amount_idx]`，索引访问必须完全匹配，任何维度缺失或多余都会导致 `IndexError: tuple index out of range`。编写前务必确认fields 中的每个索引必须是有效的 source 索引，即小于 source 列表长度、`amount` 设置与索引遍历范围一致。典型错误包括在 `domain` 级省略第4维（如 `l[i][0][0]`）、在 `dim` 级错误添加第4维（如 `l[0][0][0][0]`）、以及对 `amount=1` 的源使用多层索引遍历。复杂逻辑建议写入 `custom_operator` 引用的外部 Python 文件而非内联 lambda。
| scope | 数据结构 | 访问路径 |
|-------|---------|---------|
| `'domain'` | 4D | `l[domain_idx][dim_idx][source_idx][amount_idx]` |
| `'dim'` | 3D | `l[dim_idx][source_idx][amount_idx]` |

**约束**：`fields`中的索引必须小于`source`列表长度，`amount`设置与遍历范围一致

## 8. 求解模式与内置变量
### Z3求解模式（`calc_solution: true`，默认）
| 变量 | 含义 | 可用位置 | 注意 |
|-----|------|---------|------|
| `_model` | 单个Z3解 | `opt_formula` | 系统自动提供当前测试解 |
| `_solutions` | 所有解的列表 | `ans_formula`、`ans_assertion` | 需显式遍历获取`_model` |
| `_value` | 优化最优值 | `ans_formula` | 仅`optimize`字段存在时 |
| `_index` | 当前索引 | 动态条件/符号的`desc`、`formula` | — |
当谜题需要求解逻辑约束时，应在 YAML 中定义 `symbols`（符号）和 `conditions`（约束条件）。在此模式下，PuzzleClone 会在运行时自动生成以下**内置变量**，开发者无需在 YAML 中定义即可直接使用：
- **`_model`**：代表单个 Z3 解（模型），系统自动将其设为当前测试的解。可直接用于 `opt_formula` 中访问符号赋值，如 `get_value(_model, symbol)`。但在 `ans_formula` 中，必须显式遍历 `_solutions` 来访问 `_model`，因为系统不会自动提供当前解。
- **`_solutions`**：包含所有可能解的列表。可直接用于 `ans_assertion` 检查解的唯一性（如 `len(_solutions) == 1`），或在 `ans_formula` 中遍历处理所有解。
- **`_value`**：专用于定义了 `optimize` 字段的优化问题，表示目标函数的最优值。可在 `ans_formula` 中直接引用，如 `ans_formula: _value`。
**重要提示**：这些变量是内置变量，不需要也不应该在 `variables` 中定义，其他变量务必要定义才能使用，在yaml中定义只能在yaml中使用，在python部分中定义只能在python部分使用。
### 直接计算模式（`calc_solution: false`）
- **不生成**`_model`、`_solutions`、`_value`等内置变量
- 所有计算由`custom_operator`的自定义函数完成
- `ans_formula`中直接调用自定义函数，如`ans_formula: custom_func(param)`
对于纯计算类谜题，可通过 `custom_operator` 引入外部 Python 函数直接计算答案，并设置 `calc_solution: false`。**在此模式下，不会生成 `_model`、`_solutions`、`_value` 等内置变量**。所有计算由自定义函数完成，在 `ans_formula` 中直接调用，如 `ans_formula: custom_func(param)`。此模式适用于无需符号求解的确定性问题，且不会产生 Z3 相关变量。

## 9. 字段解析顺序（禁止前向引用）
解析顺序：`custom_operator` → `variables` → `symbols` → `conditions` → `post_generation`/`optimize` → `queries` → `desc`

**严禁**：在前面字段中使用后面字段定义的变量、符号或操作符
**逻辑外移**：复杂生成逻辑移到`custom_operator`的Python文件中

## 10. 其他
1：确保各字段及其子字段符合文档中所要求的数据类型
2：不遗留各种隐藏条件和取值范围限制
3：symbols中一定要有source字段
4: min(),max()等python内置函数不要写在yaml中，只能在python代码中使用，yaml文件需严格遵循上述yaml语法而非python语法
5：如果使用constraint: None中None不需要加引号
6.yaml中各部分需写上注释，表示各部分的功能

# YAML语法规范文档
## 教程文档 begins 

# Operators

In PuzzleClone, **operators** are powerful helper functions you can use directly in your specification files. They handle common tasks like generating random data, creating dynamic formulas, and formatting text, keeping your YAML clean and readable.

## Custom Operators
You can easily define your own reusable functions using the `custom_operator` field in your specification file.

This is perfect for housing complex logic that you use often or for keeping your YAML templates from getting cluttered.

2.  **External Python Files:** For more complex logic, it's best practice to define your function in a separate `.py` file and simply point to it.

```yaml
custom_operator:
  # Method 2: A more complex function defined in an external file.
  # PuzzleClone will import the 'reformat' function from this file.
  reformat: customs/mathexpr_generator.py
```

# Solving Optimization Puzzles

So far, we've dealt with puzzles where we need to find *any* valid solution that follows the rules. But what about puzzles where the goal is to find the **best** solution?

Problems like the classic Knapsack problem or Linear Programming challenges fall into this category. The goal isn't just to find a valid combination, but to **minimize** a cost or **maximize** a value. These puzzles can have a massive number of potential solutions, making it impossible to check them all manually.

This is where PuzzleClone's `optimize` field comes in. Powered by a symbolic optimizer, it lets you generate puzzles that find the single best answer. The `optimize` field is simple; it just needs two things:

```python
class Optimize(BaseModel):
    """Defines the goal for an optimization problem."""

    type: str
    """The goal: "minimize" or "maximize"."""

    formula: str
    """The mathematical expression to optimize."""
```

Let's dive into an example!

## Example: The Treasure Hunter's Dilemma

Consider this classic knapsack puzzle:

> You are an adventurer who has discovered N precious treasures in an ancient ruin:
> *   Treasure 1 weighs 2kg and is worth 6 gold coins.
> *   Treasure 2 weighs 2kg and is worth 3 gold coins.
> *   Treasure 3 weighs 6kg and is worth 5 gold coins.
> *   Treasure 4 weighs 5kg and is worth 4 gold coins.
> *   Treasure 5 weighs 4kg and is worth 6 gold coins.
>
> Your backpack can carry a maximum of 10kg. You want to choose which treasures to take to maximize their total value, without exceeding your backpack's weight limit.
> What is the maximum value you can obtain?

Here’s how we can build a specification file to generate endless variations of this treasure hunt:

```yaml
# =================================================================
# Puzzle Variables: The stats for our treasures and backpack.
# =================================================================
vars:
  item_num: # The total number of treasures to discover.
    type: int
    domain: "[5, 12]"
  weight: # The weight of each treasure.
    # Generates a list of `item_num` random integers, each between 1 and 10.
    formula: generate_random_list(item_num, 'int', [1, 10])
  price: # The value of each treasure.
    formula: generate_random_list(item_num, 'int', [1, 10])
  bag_size: # The maximum weight the backpack can hold.
    type: int
    # We set the bag size to be a fraction of the total weight of all items.
    # This ensures the puzzle is challenging—you can't just take everything!
    domain: "[sum(weight) // 3, sum(weight) // 2]"
  items: # The unique IDs for each treasure.
    formula: generate_letters(item_num)

# =================================================================
# Symbols: The decision for each treasure - take it or leave it?
# =================================================================
symbols:
  # 'v' will be a dictionary of item IDs to boolean symbols.
  # e.g., {'A': Bool('A'), 'B': Bool('B'), ...}
  # A symbol being True means we take the item.
  v:
    source:
    - items
    type: bool

# =================================================================
# Conditions: The single, most important rule of our adventure.
# =================================================================
conditions:
  weight_constraint: # The total weight of items taken cannot exceed the bag's capacity.
    # Let's break down this formula:
    # For each item `i`, If its symbol `v[items[i]]` is True,
    # then we add its `weight[i]` to the sum. Otherwise, we add 0.
    # The final `Sum(...)` must be less than or equal to `bag_size`.
    formula: Sum([If(v[items[i]], weight[i], 0) for i in range(item_num)]) <= bag_size

# =================================================================
# Optimization: The main objective - get the most gold!
# =================================================================
optimize:
  type: maximize # We want to make the result as large as possible.
  # This formula is similar to the weight constraint, but with price.
  # It calculates the total value of all the items we decided to take.
  formula: Sum([If(v[items[i]], price[i], 0) for i in range(item_num)])

# =================================================================
# Queries: The question we ask the user.
# =================================================================
queries:
  q1:
    desc: "What is the maximum value you can obtain?"
    # For optimization problems, `_value` is a special variable
    # that holds the final optimized result (e.g., the max value).
    ans_formula: _value
    ans_text: str(_value)

# =================================================================
# Description: The final story template for the puzzle.
# =================================================================
desc: "You are an adventurer who has discovered {item_num} precious treasures in an ancient ruin: {' and '.join(['Treasure ' + str(i + 1) + ' weighs ' + str(w) + 'kg and is worth ' + str(p) + ' gold coins' for i, (w, p) in enumerate(zip(weight, price))])}. Your backpack can carry a maximum of {bag_size}kg. You want to choose which treasures to take to maximize their total value without exceeding the weight limit. {q1}"
```

## Sample Puzzle

After running the generator, you'll get a puzzle like this:

```json
{
  "problem": "You are an adventurer who has discovered 9 precious treasures in an ancient ruin: Treasure 1 weighs 9kg and is worth 2 gold coins and Treasure 2 weighs 1kg and is worth 5 gold coins and Treasure 3 weighs 1kg and is worth 4 gold coins and Treasure 4 weighs 2kg and is worth 6 gold coins and Treasure 5 weighs 9kg and is worth 9 gold coins and Treasure 6 weighs 4kg and is worth 5 gold coins and Treasure 7 weighs 7kg and is worth 8 gold coins and Treasure 8 weighs 4kg and is worth 2 gold coins and Treasure 9 weighs 1kg and is worth 5 gold coins. Your backpack can carry a maximum of 17kg. You want to choose which treasures to take to maximize their total value without exceeding the weight limit. What is the maximum value you can obtain?\n",
  "answer": "33",
  "parameters": {
    "cond_num": 1,
    "sym_num": 9,
    "sym_type": [
      "bool"
    ],
    "opt_solution": "[v_A1 = False, v_A2 = True, v_A3 = True, v_A4 = True, v_A5 = False, v_A6 = True, v_A7 = True, v_A8 = False, v_A9 = True]"
  },
  "config": {
    "item_num": 9,
    "weight": [9, 1, 1, 2, 9, 4, 7, 4, 1],
    "price": [2, 5, 4, 6, 9, 5, 8, 2, 5],
    "bag_size": 17,
    "items": ["A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "A9"],
    "_query": {}
  }
}
```

Notice the new field in the `parameters` section: `"opt_solution"`. This not only tells you the *what* (the answer is "33") but also the *how*—it shows the exact combination of items (`True` means taken, `False` means left behind) that achieves this maximum value. It's the perfect way to verify your solution!

## Caution

**Avoid non-linear optimization:** Under the hood, PuzzleClone uses the powerful [Z3.Optimize](https://z3prover.github.io/api/html/ml/Z3.Optimize.html) module to solve these puzzles. For the `optimize` field to work, make sure the formulas in your `conditions` and the optimization `formula` are **linear**. This means you can use addition, subtraction, and multiplication by constants, but avoid things like multiplying two symbols together or using non-linear functions. Our knapsack example is perfectly linear, and it's a great template for many other optimization problems.

**About the uniqueness of the solution:** By default, the optimizer only ensures that the optimal value of the target function is accurate. However, it does not make sure that the value configurations of the symbols to satisfy the optimal result are unique. If you want to make sure a unique configuration exists, include `max_solution: 1` in the specification. This would make PuzzleClone automatically discard the puzzle if more than one optimal configuration exists.

Ready to become a puzzle-making wizard? This tutorial will guide you through the basics of PuzzleClone. We'll start with a simple example and incrementally build up to more powerful concepts and techniques. By the end, you'll be able to batch-produce your own unique logic puzzles!

## Step 1: Find Your Seed Puzzle

Every great creation starts with an idea. For us, that's a "seed puzzle" that will act as the blueprint for our generated puzzles. Let's start with a classic logic puzzle, which describes a common [Boolean Satisfiability Problem](https://en.wikipedia.org/wiki/Boolean_satisfiability_problem) (SAT):

> From a group of 7 graduates—J, K, L, M, N, P, and Q—exactly 4 will be selected for a graduation ceremony.
> The selection must satisfy the following conditions:

> *   Either J or K must be selected, but not both.

> *   Either N or P must be selected, but not both.

> *   Unless L is selected, N cannot be selected.

> *   Unless K is selected, Q cannot be selected.
>
> **Question 1:** Which of the following is a possible selection of people?
> *(Options listing groups of 4 graduates)*
>
> **Question 2:** The selected group must include:
> *(Options listing pairs like "L or M or both")*
>
> **Question 3:** Which two people cannot be selected at the same time?
> *(Options listing pairs like "J and N")*

Think of all the ways we could change this puzzle to make a new one. We could modify:

*   The total number of graduates and the number to be selected.
*   The names of the graduates.
*   The specific graduates mentioned in the rules.
*   The number of rules of each type (e.g., have more "either/or" rules).
*   The number and content of the questions and options.

With PuzzleClone, you can control all of these variations at once. How? By creating a **specification file**. Let's build one now!

## Step 2: Constructing a Specification File

At the heart of PuzzleClone is its specification file. This file uses a special language (a DSL, or Domain-Specific Language) that acts as a powerful and precise blueprint for your puzzles. Think of it as a recipe for generating puzzles.

For our graduate selection puzzle, our recipe needs these main ingredients:

*   `vars`: The basic parameters of our puzzle. This is where we define things that can change, like the number of students, their names, and any values derived from them.
*   `symbols`: The "unknowns" in our puzzle. We'll create a Boolean symbol for each student to represent whether they are selected or not.
*   `conditions`: The rules of the game. These are the logical constraints that the `symbols` must obey. We can have two types:
    *   *Static conditions*: Rules that are the same in every puzzle, like "exactly four students will be selected."
    *   *Dynamic conditions*: Rules that are randomly constructed. For example, the rule "`student1` cannot be selected unless `student2` is selected" can be generated a variable number of times, each time with different, randomly chosen students.
*   `queries`: The questions we want to ask. For multiple-choice questions, PuzzleClone lets you define how to generate both correct and incorrect options automatically.
*   `desc`: The final presentation. This is a text template that assembles all the pieces into a human-readable puzzle.

Let's create a file named `spec.yaml` and add the following content.

```yaml
# =================================================================
# Puzzle Variables: The core numbers and names for our puzzle.
# =================================================================
vars:
  p_num: # The total number of students.
    type: int
    domain: "[6, 12]" # We'll randomly pick a number between 6 and 12.
  select_num: # The number of students to be selected.
    type: int
    domain: "[p_num // 2 - 1, p_num // 2 + 1]" # A range based on p_num.
  names: # The students' names.
    # `generate_letters` is a built-in helper to create unique names.
    formula: generate_letters(p_num)
  name_desc: # A nicely formatted string of all student names.
    formula: "', '.join(names)"

# =================================================================
# Symbols: The logical entities that the puzzle will solve for.
# =================================================================
symbols:
  # 'events' will be a dictionary of student names to boolean symbols.
  # e.g., {'J': Bool('J'), 'K': Bool('K'), ...}
  events:
    source: # The keys for our dictionary come from the 'names' variable.
    - names
    type: Bool # Each symbol will be a Boolean (True/False).
    # This is the default description when a symbol is True.
    desc: "{_names} is selected for the ceremony"

# =================================================================
# Conditions: The rules and constraints of the puzzle.
# =================================================================
conditions:
  # --- Static Condition ---
  the_number_of_selections: # This rule is always present.
    # The sum of all 'events' symbols must equal 'select_num'.
    # This enforces that the correct number of students are selected.
    formula: Sum(events) == select_num
    desc: "{select_num} people will be selected for the graduation ceremony"

  # --- Dynamic Conditions ---
  # The following conditions will be generated a random number of times.
  s1_and_s2_have_one_selected: # Rule type 1: "Either A or B, but not both".
    domain: "[1, 3]" # Generate between 1 and 3 of these rules.
    source:
    - events # Parameters for this rule will be drawn from our 'events' symbols.
    amount:
    - '2' # Draw 2 symbols for each rule instance.
    # Now, we create the logical formula for this rule.
    # `_sym` is a special variable holding the drawn symbols.
    # `_sym[0][0]` is the first symbol, `_sym[0][1]` is the second.
    formula: Xor(_sym[0][0], _sym[0][1]) # Xor means "exclusive or".
    # `get_p` retrieves the original property (like the name) of a symbol.
    desc: "Either {get_p(_sym[0][0], 'names')} or {get_p(_sym[0][1], 'names')} is selected, but not both."

  s1_cannot_be_selected_unless_s2_is_selected: # Rule type 2: "A implies B".
    domain: "[1, 3]" # Generate between 1 and 3 of these rules.
    source:
    - events
    amount:
    - '2'
    # The formula `Implies(A, B)` is logically equivalent to "If A, then B".
    # This translates to "Unless B is true, A cannot be true".
    formula: Implies(_sym[0][1], _sym[0][0])
    desc: "Unless {get_p(_sym[0][0], 'names')} is selected, {get_p(_sym[0][1], 'names')} cannot be selected."

# =================================================================
# Queries: The questions to be asked, with auto-generated options.
# =================================================================
queries:
  # --- Question 1: Find a valid group ---
  q1:
    desc: "Which of the following is a possible selection of people?"
    opt_num: 5 # Generate 5 multiple-choice options.
    # To generate a candidate option, we'll draw a group of students.
    source:
    - events
    amount:
    - select_num # Draw 'select_num' students. The result is stored in `_opt`.
    # How do we know if an option is correct? We check it against the solutions.
    # `_model` is a special variable representing a valid solution found by the solver.
    # We check if every student in our option (`_opt`) is actually selected in the solution (`_model`).
    opt_formula: sum([get_value(_model, _opt[0][i]) for i in range(select_num)]) == select_num
    cond: any # An option is CORRECT if it's valid in ANY possible solution.
    # This defines how to display each option's text.
    opt_text: "{', '.join(get_p(_opt[0], 'names'))}"

  # --- Question 2: Find a necessary pair ---
  q2:
    desc: "The selected group of people must include:"
    opt_num: 4
    source:
    - events
    amount:
    - '2' # Candidate options are pairs of students.
    cond: all # An option is CORRECT if it holds true in ALL possible solutions.
    # The formula is true if at least one of the two students in the pair is selected.
    opt_formula: sum([get_value(_model, _opt[0][i]) for i in range(2)]) >= 1
    opt_text: "{get_p(_opt[0][0], 'names')} or {get_p(_opt[0][1], 'names')} or both."

  # --- Question 3: Find an impossible pair ---
  q3:
    desc: "Which two people cannot be selected at the same time?"
    opt_num: 5
    source:
    - events
    amount:
    - '2'
    cond: all # This must be true for ALL possible solutions.
    # The formula is true if the sum of the two selected students is 1 or 0 (i.e., not both are selected).
    opt_formula: sum([get_value(_model, _opt[0][i]) for i in range(2)]) <= 1
    opt_text: "{get_p(_opt[0][0], 'names')} and {get_p(_opt[0][1], 'names')}"

# =================================================================
# Description: The final text template for the puzzle.
# =================================================================
desc: >
    From a group of {p_num} graduates ({name_desc}), {the_number_of_selections}.
    The selection must satisfy the following conditions:\n
    {s1_and_s2_have_one_selected}\n{s1_cannot_be_selected_unless_s2_is_selected}\n{queries}\n"
```
# Randomization

When PuzzleClone creates a dynamic condition, a derived symbol, or a set of options, it doesn't just pick things at random. It follows a structured, multi-level process that you can control with remarkable precision. This section explains how that process works. We will first introduce the standard approach, and then move on details of advanced strategies.

## The Standard Randomization Workflow

Think of generating a set of rules or symbols as running a sophisticated assembly line. This assembly line has a three-level hierarchy:

1.  **Domain:** The highest level. If you ask for 3 conditions, the process will run 3 times, once for each "domain" or top-level item.
2.  **Dimension:** The middle level. Within each domain, you can have multiple parts or "dimensions." For example, a student's statement might have two clauses ("It's not iron, *and* it's not copper"). This would be a symbol with `dim: 2`. For standard conditions and options, `dim` is always 1.
3.  **Source:** The lowest level. For each dimension, PuzzleClone draws values from one or more data `source` pools you provide (like a list of numbers or names).

The randomization process flows from the top down:

> For each **Domain**...

> For each **Dimension** in that Domain...

> For each data **Source**...

> ...select the specified `amount` of items.

The selected items are stored in special reserved variables: `_sym` for symbols and conditions, and `_opt` for query options. You can access a specific selected value using the format `_sym[<source_index>][<amount_index>]`.

**Pro Tip:** If you omit the `amount` field, PuzzleClone defaults to selecting exactly one item from that source. In this simpler case, you can access the value directly with `_sym[<source_index>]`.

The real power comes from adding constraints at each of these levels to guide the selection process.

### Level 1: Source Constraints

These constraints control how items are picked *from* a single source pool.

*   `order`: Controls whether the selection order matters.
    *   `true`: **Permutation**. `[A, B]` is different from `[B, A]`.
    *   `false` **Combination**. `[A, B]` is the same as `[B, A]`.
*   `duplicate`: Controls whether an item can be selected more than once from the same source.
    *   `true`: Duplicates are allowed.
    *   `false` All selected items must be unique.

### Level 2: Dimension Constraints

These constraints apply *between* the different sources used within a single dimension. They are perfect for preventing illogical combinations.

The primary tool here is `dim_cond`, which ensures that the items selected from different sources are not all identical. For example, in a statement like "X implies Y," you might want to ensure that X and Y are not the same person.

`dim_cond: [[0, 1]]` means: "The item selected from `source[0]` and the item from `source[1]` cannot be the same at the same time."

If you don't specify `dim_cond`, PuzzleClone defaults to ensuring that the selections for a dimension differ in at least one source, promoting variety.

### Level 3: Domain Constraints

These constraints apply *between* the final, fully-formed items (e.g., between two different conditions).

The `domain_cond` field (which is `true` by default) is a simple boolean that prevents the generator from creating two or more completely identical items. For example, it stops a puzzle from having the exact same rule listed twice.

### Going Further: Custom Constraints

When the built-in constraints aren't enough for your complex logic, you can define your own rules with `custom_cond`. This is a list of constraint objects, where each object has three parts:

*   `scope`: Where the constraint applies. Can be `'dim'` or `'domain'`.
*   `fields`: A list of source indices that the constraint applies to.
*   `constraint`: The logic, written as a simple Python `lambda` function string, if `lambda` function is too complex avoiding use custom_cond.

#### Example 1: The House Number Puzzle

Let's generate rules for a puzzle where a house number must satisfy several conditions.
> *   If it's a multiple of 4, then it's in the 60s.
> *   If it's not a multiple of 5, then it's in the 70s.
> *   If it's not a multiple of 8, then it's in the 80s.

> What is the house number?

When we randomize this, we want to ensure that each rule uses a **unique divisor** (4, 5, 8) and a **unique decade** (60s, 70s, 80s). We can enforce this with `custom_cond`.

```yaml
conditions:
  number_condition:
    source:
    - range(3, 10) # source[0]: the divisor
    - range(2, 10) # source[1]: the decade (e.g., 6 for 60s)
    - "['eq', 'neq']" # source[2]: whether it's a multiple or not
    domain: "[3, 7]" # Generate 3-7 of these conditions
    formula: Implies(...)
    custom_cond:
    # This rule applies across all generated conditions ('domain').
    # It ensures the values from `fields: [0]` (the divisor) are all unique.
    - scope: domain
      fields: [0]
      constraint: None # None is a shortcut for "must be unique"
    # This rule does the same for `fields: [1]` (the decade).
    - scope: domain
      fields: [1]
      constraint: None
    desc: "({_index + 1}) If the number is {'not ' if _sym[2] == 'neq' else ''}a multiple of {_sym[0]}, then it is a number from {_sym[1] * 10} to {_sym[1] * 10 + 9}."
```

#### Example 2: The Mystery Ore Puzzle (Revisited)

Recall the puzzle introduced in the [Symbols, Conditions, and Queries](symbols.md) section where students make two-part statements about an ore. A student shouldn't make a nonsensical claim like "It is tin, but it is not tin." We can use `dim_cond` to prevent picking the same ore twice.

But what if we have a stylistic rule, like "a student cannot make two positive claims"? For instance, we want to prevent statements like "It is iron, *and* it is tin." We can enforce this with a custom `lambda` constraint.

```yaml
symbols:
  speech_s:
    source:
    - stones_s # source[0]: a list of ore symbols
    - "[False, True]" # source[1]: False for "is not", True for "is"
    domain: student_num
    dim: 2 # Each speech has two clauses (dimensions)
    dim_cond: # Prevent "It's not tin, but it is not tin"
    - - 0 # The ore from source[0] must be different in the two dimensions.
    custom_cond:
    - scope: dim # This constraint applies to the 2 dimensions within one speech.
      fields: [1] # It looks at the values selected from source[1] ([False, True]).
      # The lambda gets a list of the selections. `sum(...)` counts the number of `True`s.
      # This logic says: "The number of positive 'is' claims must be one or zero."
      constraint: 'lambda l: sum(subl[0][0] for subl in l) <= 1'
    formula: _sym[0] == _sym[1]
    desc: "{students[_index]} says: \"It {'is' if _sym[1] else 'is not'} {get_p(_sym[0], 'stones')}\""
```

## Solve-then-constrain

So far, we've introduced the standard workflow of generating random values for our puzzle variables one by one. This works great for many puzzles, but what if the variables themselves have complex, interlocking constraints? What if generating them independently has almost zero chance of creating a valid, solvable puzzle?

This is where a more advanced technique comes into play: using the solver *itself* to generate the random parameters.

### Example: The Wine Merchant's Puzzle

Let's look at a puzzle that's tricky to generate with simple randomization:

> A wine merchant has 6 barrels of wine and beer, with the following capacities: 30, 32, 36, 38, 40, and 62 gallons.

> *   Five of the barrels contain wine, and one contains beer.

> *   The first customer buys 2 barrels of wine.

> *   The second customer buys twice the *volume* of wine as the first customer.
>
> Which barrel contains the beer? (Barrels are sold whole).

> A. 30
> B. 40
> C. 42
> D. 62

Think about the numbers here. To create a new version of this puzzle, we need to generate a set of barrel volumes where a subset of them (the second customer's purchase) is exactly double the volume of another, disjoint subset (the first customer's purchase). If we just generate random numbers for the barrels, the probability of them satisfying this strict condition is astronomically low. We'd be generating invalid puzzles all day!

To solve this, PuzzleClone uses a clever two-step process:

1.  **Step 1: Generate the Scenario.** We treat the *puzzle parameters themselves* (like the barrel volumes) as unknown symbols. We write down all the constraints they must follow. Then, we ask the symbolic solver to find a valid solution. This solution gives us a complete, valid scenario: the barrel volumes, which barrel has beer, and which barrels each customer bought.
2.  **Step 2: Generate the Puzzle.** Now that we have a valid set of barrel volumes from Step 1, we "lock them in" as fixed parameters. We then run the solver *again* on the actual puzzle, this time to find the final answer (e.g., which barrel has beer). We also make sure this puzzle has a unique solution to avoid ambiguity for the user.

In the PuzzleClone DSL, we achieve this using the `post_generation` field. It allows us to inject new information *after* the first solving step.

```python
class PostGen(BaseModel):
    """
    Defines actions to take after the initial scenario is solved,
    but before the final puzzle is generated.
    """
    post_gen_vars: Optional[Dict[str, str]] = None
    """Extract values from the initial solution (`_sol`) to create new, fixed variables.
    
    Key: The name of the new variable we are creating.
    Value: A Python expression to compute the variable's value from the solution.
    """

    post_gen_conditions: Optional[Dict[str, StaticCondition]] = None
    """Add new, final constraints to the puzzle.
    
    Key: The name of the new constraint.
    Value: The formula for the constraint, which typically uses the `post_gen_vars`.
    """
```

Here is an example specification file for the wine puzzle:

```yaml
variables:
  wine_num: # Total number of barrels (wine + beer)
    type: int
    domain: "[6, 12]"
  beer_num: # Number of beer barrels
    type: int
    domain: "[1, 2]"
  bought_wine_of_first_customer: # Barrels of wine the first customer buys
    type: int
    domain: "[1, wine_num // 2]"
  vol_times: # How many times more wine the second customer buys
    type: int
    domain: "[2, 5]"
  wines: # Unique IDs for our barrels
    formula: generate_letters(wine_num)

symbols:
  # This is a powerful multi-attribute symbol! For each barrel, we have two unknowns:
  # - 'volume': An integer representing its capacity.
  # - 'belonging': An integer representing its status:
  #   0 = beer, 1 = bought by customer 1, 2 = bought by customer 2.
  wine_s:
    source:
    - wines
    attr:
    - volume
    - belonging
    type:
    - int
    - int

# =================================================================
# STEP 1: Define the constraints for a valid scenario.
# The solver will find values for 'volume' and 'belonging' that satisfy all these.
# =================================================================
conditions:
  # The 'belonging' status for each barrel must be 0, 1, or 2.
  wine_belonging:
    formula: And([Or(x == 0, x == 1, x == 2) for x in wine_s.get('belonging')])
  # The number of beer barrels must be correct.
  wine_0:
    formula: Sum([If(x == 0, 1, 0) for x in wine_s.get('belonging')]) == beer_num
    desc: "{beer_num} of the barrels contain beer"
  # The number of barrels for customer 1 must be correct.
  wine_1:
    formula: Sum([If(x == 1, 1, 0) for x in wine_s.get('belonging')]) == bought_wine_of_first_customer
    desc: "the first customer bought {bought_wine_of_first_customer} barrels of wine"
  # The core rule: Customer 2's total volume is N times Customer 1's.
  wine_times:
    formula: Sum([If(x1 == 2, x2, 0) for x1, x2 in zip(wine_s.get('belonging'), wine_s.get('volume'))])
      == vol_times * Sum([If(x1 == 1, x2, 0) for x1, x2 in zip(wine_s.get('belonging'), wine_s.get('volume'))])
    desc: "the second customer bought {vol_times} times the volume of wine as the first"
  # Give the volumes a reasonable range.
  wine_volume_domain:
    formula: And([And(x > 0, x <= 50) for x in wine_s.get('volume')])
  # Ensure all barrel volumes are unique.
  wine_volume_distinct:
    formula: gen_event_count_condition(wine_s.get('volume'), 'distinct')

# =================================================================
# STEP 2: Use the solution from Step 1 to build the final puzzle.
# =================================================================
post_generation:
  # Create a new variable 'vol' by extracting the solved volumes from the initial solution `_sol`.
  post_gen_vars:
    vol: get_value(_sol, wine_s.get('volume'))
  # Now, add a new, hard-coded constraint that locks in these volumes for the final puzzle.
  post_gen_conditions:
    vol_cond:
      formula: And([wine_s[w].get('volume') == vol[i] for i, w in enumerate(wines)])

queries:
  q1:
    desc: "Which barrel{'s' if beer_num > 1 else ''} contain{'s' if beer_num == 1 else ''} beer? (Barrels are sold whole)"
    opt_num: 4
    source:
    - range(0, wine_num) # Options are indices of barrels
    amount:
    - beer_num
    cond: all # The option must be correct in all solutions (should be unique).
    # An option is correct if the 'belonging' status of the chosen barrel is 0 (beer).
    opt_formula: sum([get_value(_model, wine_s[wines[_opt[0][i]]].get('belonging'))
      == 0 for i in range(beer_num)]) == beer_num
    # Display the volume of the barrel in the option text.
    opt_text: "{', '.join([str(vol[_opt[0][i]]) for i in range(beer_num)])}"

desc: "A wine merchant has {wine_num} barrels of wine and beer, with capacities of: {', '.join([str(v) + ' gallons' for v in vol])}.
 There are {wine_num - beer_num} barrels of wine. {wine_0}, {wine_1}, and {wine_times}. All wine barrels are sold.\n{q1}"
```

### Sample Puzzle

The resulting generated puzzle looks clean and perfectly valid, hiding all the complex generation logic from the user:

```json
{
    "problem": "A wine merchant has 9 barrels of wine and beer, with capacities of: 1 gallons, 2 gallons, 3 gallons, 4 gallons, 5 gallons, 6 gallons, 8 gallons, 29 gallons, 30 gallons. There are 8 barrels of wine. 1 of the barrels contain beer, the first customer bought 1 barrels of wine, and the second customer bought 2 times the volume of wine as the first. All wine barrels are sold.\nWhich barrel contains beer? (Barrels are sold whole)\nA. 5\nB. 3\nC. 6\nD. 1\n",
    "answer": "D",
    "parameters": {
        "cond_num": 7,
        "sym_num": 9,
        "sym_type": "[int]"
    },
    "config": {
        "wine_num": 9,
        "beer_num": 1,
        "bought_wine_of_first_customer": 1,
        "vol_times": 2,
        "wines": "['A1', 'A2', 'A3', 'A4', 'A5', 'A6', 'A7', 'A8', 'A9']",
        "_sol_id": 0,
        "vol": "[1, 2, 3, 4, 5, 6, 8, 29, 30]",
        "_queries": {
            "q1": {
                "pool": "[[['__4__']], [['__2__']], [['__5__']], [['__0__']]]"
            }
        }
    }
}
```

By using this two-step "solve-then-constrain" method, you can generate puzzles with incredibly complex and interdependent parameters that would be nearly impossible to create otherwise.

# Specification

In this section, we introduce the details of PuzzleClone's specification file. The meaning and format of each attribute will be explained here. Please note that the attributes will be parsed **in order**, and the order is the same as the introduction order below. For example, as the first attribute introduced below, `custom_operator` is processed first, so operators defined in this attribute can be used by any other attributes. But the opposite is invalid: **please make sure when specifying an attribute, don't use any variables, symbols, or operators defined in attributes that will be later parsed.** In addition, please make sure the names for custom operators, variables, symbols, and conditions do not duplicate or conflict with Python reserved words.

## custom_operator

**Type:** `Dict[str, str]`

Dictionary of custom operators. You can define a list of custom operators (functions) here for later use in the definition of variables, symbols, and conditions.

Key: Operator name.

Value: Python lambda-expression string defining the operator OR the path to a Python file containing the operator definition (the path should be relative to the root directory).

**Example:**
```
custom_operator:
    double: "lambda x: x * 2"
    reformat: "mathexpr_generator.py" #The "reformat" function needs to be defined in the "mathexpr_generator.py" file.
```

## variables

**Type:** `Dict[str, Variable]`

Dictionary of custom variables. Variables should be defined in order without dependency conflicts, i.e., the definition of previous variables should not include any variables defined later.

**Key:** Variable name.

**Value:** A `Variable` object with the following attributes. Please note that PuzzleClone supports two mutually exclusive ways of defining variables: 

- By specifying `type` and `domain`.
- By providing a custom formula in `formula`.

### Variable Attributes

#### type
The type of the variable.只能在int,bool,float里面选，不能是str。
**Examples:**

- `int`: Represents an integer variable.
- `bool`: Represents a boolean variable.

#### domain
**Type:** `Optional[str]`

The domain of the variable.

**Examples:**

- `"[1, 10]"`: Represents integers from 1 to 10.
- `"[True, False]"`: Represents boolean values.
- `"['red', 'blue', 'green']"`: Represents a selection from the given options.

#### formula
**Type:** `Optional[str]`

The formula used to initialize the variable.

**Example:**

- `"randint(1,6) + randint(1,6)"`: Represents the sum of two dice rolls.

**Notes:**

- If `formula` is defined, `type` and `domain` must not be defined.
- If `formula` is not defined, both `type` and `domain` must be defined.

**Example:**
```yaml
variables:
    n:
        type: "int"
        domain: "[3, 5]"
    dice_sum:
        formula: "randint(1,6) + randint(1,6)"
```

#### diff_factor
Please ensure that at least one variable has a `diff_factor` field, as I need to use this field to evaluate the difficulty of the problem.
**Type:** `int`

"An optional heuristic factor indicating the contribution of the variable's value to the puzzle difficulty. The final heuristic score is calculated using the diff_factor of all variables.

    1: Positive correlation (larger values = higher difficulty).

    -1: Negative correlation (smaller values = higher difficulty).

    0 (Default): The variable has no effect on difficulty.

If a variable impacts the puzzle's complexity, please explicitly assign it a diff_factor."

example:
variables:
  filled_num:
    type: int
    domain: "[49, 56]"
    diff_factor: -1
  p_num:
    type: int
    domain: "[4, 10]"
    diff_factor: 1
## symbols

**Type:** `Optional[Dict[str, Union[DefinedSymbol, DerivedSymbols, DerivedSymbol]]]`

Dictionary of symbol definitions. Symbols are the core elements in puzzle generation representing entities in the puzzle. Symbols differ from Variables in that Symbols are often unknown and to be solved, while Variables are often known values explicitly specified in the puzzle description.

**Key:** Symbol name.

**Value:** A symbol object which can be one of:

- `DefinedSymbol`: Basic symbol definition
- `DerivedSymbol`: Symbol derived from other symbols using operators
- `DerivedSymbols`: Container for multiple derived symbol templates with random counts (i.e., a fixed number of symbols will be generated, but each symbol can randomly follow the structure defined in any of the provided templates.)

### DefinedSymbol

Defines basic symbol templates used in puzzle generation.

**Note:** Symbols defined in this attribute will be processed as follows. First, PuzzleClone iterates over all values of each data source defined in `source` below. Each value (if there is one data source) or each unique value pair (if there are multiple data sources) will be used as a *key* and mapped to a Z3 symbol, with the symbol's content dependent on `type`, `attr`, and `desc`. One can use `<symbol_name>[<key>]` to get the Z3 symbol corresponding to the provided key. If only the list of Z3 symbols are needed, use `<dict_name>.to_list()` or `list(<dict_name>)` method to convert the dictionary values to a list.

#### source
**Type:** `List[str]`

A list of data sources. Each element should be a string of the data source's name (e.g., variables). When one data source is provided, each value of that data source will be used as a symbol key. When multiple sources exist, each value tuple in the Cartesian Product of the data sources' values will be used as a symbol key.

**Examples:**

- When length is 1: The primary key is a string.
  - Example: `source = ["children"]` with `children = ["Alice", "Bob"]` will generate two symbols with primary keys "Alice" and "Bob".
  
- When length > 1: The primary key is a tuple.
  - Example: `source = ["children", "adults"]` with `children = ["Alice", "Bob"]`, `adults = ["Chris"]` will generate symbols with primary keys `("Alice", "Chris")` and `("Bob", "Chris")`.

#### attr
**Type:** `Optional[List[str]]`

List of symbol attributes defining additional characteristics.

**Examples:**

- `["color", "size"]` indicates the symbol has color and size attributes.

**Notes:**

- When `None` (default), symbols can be accessed directly via dictionary keys (e.g., `symbol[key]`).
- When specified, symbols must be accessed using `get()` method (`symbol[key].get('color')`).

#### type
**Type:** `Union[str, List[str]]`

Type definition rules for the symbol. When `attr` is `None`, the value should be a *single type*. Otherwise, the value should be a list of *single types*. The list should has the same length with the value of `attr`, with each type in the list corresponding to each attribute of the symbol.

**Valid single types:** `'int'`, `'bool'`, `'float'`.

**Examples:**

- Single type string when `attr` is `None`: `"bool"`
- Type list matching `attr` length when `attr` exists: `["int", "bool"]`

#### desc
**Type:** `Optional[Union[str, List[str]]]`

Description template for the symbol. Similar to `type`, the type of this attribute should be `str` if `attr` is `None`, or `List[str]` otherwise (length equal to `attr`).

**Examples:**

- Single string when no attributes: `"Basic proposition symbol"`. It can also be a Python f-string, e.g., `{_names} is selected` (the prefix 'f' is omitted here). To use the values in the data sources, the value if the brackets can be "_" appended with the data source name.
- List matching `attr` length when attributes exist: `["Color description", "Size description"]`

### DerivedSymbol

Symbols from existing ones using operators or formulas. The derivation works by first randomly selecting a number of values from the `source` list and creating new symbols with the selected values.

**Selection Process (before optimization):**

1. For each domain (total count specified by `domain`):
    - a. For each dimension (count specified by `dim`):
        - i. For each data source in `source`:
            - Select `amount[k]` items from `source[k]` following `order` and `duplicate` rules
    - b. Verify dimension-level conditions (`dim_cond` and custom conditions with `scope='dim'`)
2. Verify domain-level conditions (`domain_cond` and custom conditions with `scope='domain'`)

#### source
**Type:** `List[str]`

Data sources for the selection. Each element must be a string representing either:

- A stringified list of literals (e.g., `'[True, False]'`)
- A variable name containing the data

#### amount
**Type:** `Optional[list]`

Number of items selected from each data source.

**Examples:**

- `["2", "1"]`: Select 2 items from first source, 1 from second
- `None`: Select exactly 1 item from each source (default)

**Note:**

- Length must match `source`
- Each value must be a string (literal or variable name)

#### order
**Type:** `Optional[List[bool]]`

Permutation configuration per data source during selection. Controls whether selection order matters:

- `True`: Permutation (order matters)
- `False`: Combination (order doesn't matter)

**Default:** All `True` (order matters for all sources)

**Note:** Length must match `source`

#### duplicate
**Type:** `Optional[List[bool]]`

Selection repetition rules per data source during selection. Controls whether duplicates are allowed:

- `True`: Allow duplicate selections
- `False`: Disallow duplicates

**Default:** All `False` (no duplicates allowed)

**Note:** Length must match `source`

#### domain
**Type:** `Optional[str]`

Total number of selections.

**Examples:**

- `"5"`: Make 5 selections from the data sources
- `"n"`: Use variable `n` to determine count

**Note:** Must be a string representing a literal or variable name

#### domain_cond
**Type:** `bool`

Global repetition rule for symbol selection. Controls whether identical symbol combinations are allowed:

- `True`: Disallow identical combinations
- `False`: Allow duplicates

**Default:** `True` (no identical combinations)

#### dim
**Type:** `int`

Number of dimensions for the derived symbol.

**Example:** `2` generates two-dimensional symbol matrix (useful for statements with multiple clauses).

**Default:** `1`

#### dim_cond
**Type:** `Optional[list]`

Inter-dimensional constraints (list of conditions).

**Example:** `[[0, 1], [2]]` means values from `source[0]` and `source[1]` cannot be identical at the same time **AND** values from `source[2]` cannot be identical.

**Note:** Cannot contain duplicate indices.

**Default:** `[[0, 1, ..., len(source)]]` (i.e., all selections must be different in at least one source).

#### custom_cond
**Type:** `Optional[list]`

Custom constraint dictionaries containing:

- `scope`: Application level (`'domain'`/`'dim'`)
- `fields`: List of field indices from source
- `constraint`: Constraint logic expression. Must be a valid Python lambda function string.
  - When `scope="domain"`, the input is a 4-dimensional list, where the selected values can be fetched by `l[domain_index][dim_index][source_index (in 'fields')][amount_index]`.
  - When `scope="dim"`, the input is a 3-dimensional list, where the selected values can be fetched by `l[dim_index][source_index (in 'fields')][amount_index]`.

#### formula
**Type:** `Optional[str]`

Symbol generation formula using Python syntax.

#### desc
**Type:** `str`

The description text associated with each symbol. To refer to the symbol key, one can use the reserved word `_sym`, which is a 1-dimensional list if `account` is `None` (`_sym[k]` stands for the value of the `k`-th data source in the key), or a 2-dimensional list if `account` is not `None` (`_sym[j][k]` stands for the `k`-th value of the `j`-th data source in the key).

**Default:** `""`

**Example:**
```yaml
# Seed puzzle: There are three boys: A, B and C. One boy broke the vase. When Mom asked them, they responded as follows: A said that C didn't break the vase. B said that A broke the vase. C said that A didn't break the vase. Mom knew that there was exactly one boy who was lying. Question: Who broke the vase?
# In this seed puzzle, the words from the boys were modeled as "symbols" rather than "conditions" because a condition must be true in the final solution while a symbol's value can be either true or false.
symbols:
  names_s: # symbols that represent if each boy broke the vase
    source:
    - names # the names of the boys
    type: Bool
    desc: "{_names} broke the vase"
  speeches_s: # symbols that represent the words from each boy
    source:
    - names_s
    - "[True, False]"
    domain: p_num
    domain_cond: false
    formula: _sym[0] == _sym[1]
    desc: "{names[_index]} said that {get_p(_sym[0], 'names')}{'broke' if _sym[1] else 'didn't break'} the vase."
```

### DerivedSymbols

For deriving a fixed number of symbols of different templates. (i.e., a fixed number of symbols will be generated, but each symbol can randomly follow the structure defined in any of the provided templates.)

#### total
**Type:** `str`

Total number of symbols to generate.

#### templates
**Type:** `List[DerivedSymbol]`

List of symbol templates for generation.

## conditions

**Type:** `Optional[Dict[str, Union[StaticCondition, DynamicCondition]]]`

Conditions defining constraints on symbols and variables.

**Key:** Condition name.

**Value:** A condition object which can be one of:

- `StaticCondition`: Basic constraint definition
- `DynamicCondition`: Advanced constraints whose formulas depend on the selection of values from multiple data sources.

### StaticCondition

Basic constraint definition for puzzle rules.

#### formula
**Type:** `str`

Constraint logic expression using Python syntax.

**Example:** `"x + y < 10"`

#### desc
**Type:** `Optional[str]`

Natural language description for the constraint.

**Example:** `"Sum of two numbers must be less than 10"`

**Default:** `None`

### DynamicCondition

Advanced constraints whose formulas depend on the selection of values from multiple data sources. Includes all attributes from `StaticCondition` plus additional ones listed below.

#### source
**Type:** `list`

Data sources (same format as `DerivedSymbol.source`).

#### amount
**Type:** `Optional[list]`

Number of selections per data source (same format as `DerivedSymbol.amount`).

#### order
**Type:** `Optional[List[bool]]`

Permutation configuration(same format as `DerivedSymbol.order`).

**Default:** All `True`

#### duplicate
**Type:** `Optional[List[bool]]`

Repetition rule configuration (same format as `DerivedSymbol.duplicate`).

**Default:** All `False`

#### domain
**Type:** `Optional[str]`

The range of total condition count. Must be a range string `"[min, max]"`. If `None`, one condition will be generated.

**Example:** `"[1, 5]"`: Generate between 1 and 5 conditions.

#### domain_cond
**Type:** `bool`

Global repetition rule for selection (same format as `DerivedSymbol.domain_cond`).

**Default:** `True`

#### custom_cond
**Type:** `Optional[list]`

Custom constraints (same format as `DerivedSymbol.custom_cond`).

**Example:**
```yaml
conditions:
    basic_constraint:
        formula: "x + y < 10"
        desc: "The sum of x and y must be less than 10."
    
    dynamic_constraint:
        source: ["children"]
        domain: "[2, 4]"
        formula: "age[_sym[0]] > 5"
        desc: "{_sym[0]}'s age is greater than 5."
```

## calc_solution

**Type:** `bool`

Whether to compute solutions (`true` by default). It will be set to `false` in some cases when no SMT calculation is needed at all to derive the puzzle solution.

**Default:** `True`

## max_solution

**Type:** `int`

Maximum number of solutions to generate. This attribute can be set to prevent over time-consuming calculation.

**Note:**

- Here, "solution" refers to a valid configuration of all symbols that satisfies all constraints (i.e., a Z3 solution). It does NOT mean the number of valid answers to the final question in the puzzle.
- If the number of solutions exceeds this limit, the solver will stop and raise an exception.

**Default:** `6000`

## post_generation

**Type:** `Optional[PostGen]`

Initialization after computing the problem solution for the first time. Applicable for scenarios where parameters in the actual puzzle description need to be computed using Z3. In these cases, one solution will be randomly selected from all Z3 solutions (accessible by the reserved word `_sol`), and the solution can be used to determine the puzzle parameters. After this initialization, the Z3 solver will be called again to solve the updated model.

### PostGen Attributes

#### post_gen_vars
**Type:** `Optional[Dict[str, str]]`

Extracting the values of symbols from `_sol` (the selected solution) as new variables.

**Key:** The new variable name.

**Value:** The expression to compute the variable value, which can be a string of a Python expression.

#### post_gen_conditions
**Type:** `Optional[Dict[str, StaticCondition]]`

New constraints to add based on the selected solution.

**Key:** The new constraint name.

**Value:** A string of the formula for the constraint.

**Example:**
```yaml
post_generation:
    post_gen_vars:
        max_value: "max([_sol[key] for key in _sol])"
    post_gen_conditions:
        new_constraint:
            formula: "x < max_value" # x is a symbol defined before
            desc: "x must be less than the maximum value."
```

## optimize

**Type:** `Optional[Optimize]`

Optimization target definition (for optimization problems only).

### Optimize Attributes

#### type
**Type:** `str`

Optimization type (i.e., whether the puzzle aims to maximize or minimize a given formula).

**Valid Values:**

- `"minimize"`: Minimize the formula
- `"maximize"`: Maximize the formula

#### formula
**Type:** `str`

Formula to optimize.

**Example:**
```yaml
optimize:
    type: "minimize"
    formula: "x + 2*y"
```

## queries

**Type:** `Optional[Dict[str, Union[QuerySelectionWithMultipleTemplates, QuerySelectionWithSingleTemplate, Query]]]`

Dictionary of question definitions.

**Key:** Query name.

**Value:** A query object which can be one of:

- `Query`: Open-ended question
- `QuerySelectionWithSingleTemplate`: Multiple-choice question whose options follow a single template
- `QuerySelectionWithMultipleTemplates`: Multiple-choice question whose options follow multiple templates

### Query

#### desc
**Type:** `str`

Question description text (may contain placeholders).

**Example:** `"What is the value of x?"`

#### ans_formula
**Type:** `str`

Answer generation formula. The result can be referred to as `_ans` and used in `ans_text`.

#### ans_text
**Type:** `str`

A textual string representing the puzzle answer. Can be a normal string or a Python f-string (no need to specify the prefix "f").

#### ans_assertion
**Type:** `Optional[str]`

Assertion for answer validation. For example, if the puzzle should only have one valid solution, one can use `len(_solutions) == 1`. (Note: this assertion means that there is only one Z3 solution. While in most cases it will lead to a unique solution for the entire puzzle, it is not always the case, so please be cautious.)

**Default:** `'len(_solutions) == 1'`

## desc

**Type:** `str`

Overall template description for puzzle description. Should be a regular Python string or a Python f-string without the prefix "f". E.g., `There are three boys: {', '.join(names)}. ...` where `names` is a list of names defined in the variables of the puzzle specification.
# Symbols, Conditions, and Queries

In this section, we will dive into the detailed features within the symbols, conditions, and queries in PuzzleClone's specfications.

## Symbols

Think of symbols as the "unknowns" or the "moving parts" of your puzzle. They are the logical variables that the solver will work to figure out. PuzzleClone offers several powerful ways to create and define them.

### Mapping Variables to Symbols

At its simplest, you create symbols by mapping them to a list of names or items you defined in `vars`. We saw this in the Quick Start, where we mapped student names to Boolean symbols representing their selection status.

```yaml
symbols:
  # 'events' will be a dictionary of student names to boolean symbols.
  # e.g., {'J': Bool('J'), 'K': Bool('K'), ...}
  events:
    source: # The keys for our dictionary come from the 'names' variable.
    - names
    type: Bool # Each symbol will be a Boolean (True/False).
    # This is the default description when a symbol is True.
    desc: "{_names} is selected for the ceremony"
```

Under the hood, PuzzleClone treats `events` as a dictionary. You can access an individual symbol using its key, like `events["<student_name>"]`.

#### Multiple Sources for Complex Mappings

What if your puzzle involves matching students to different groups? For a rule like, "If Student A is in Group X, then Student B must be in Group Y," you need symbols for each `(student, group)` possibility. PuzzleClone handles this by accepting multiple sources.

```yaml
symbols:
  events:
    source:
    - names
    - groups
    type: Bool # Each symbol will be a Boolean (True/False).
    desc: "{_names} is assigned to group {_groups}"
```

PuzzleClone will create a symbol for every possible pair in the Cartesian Product of the sources. You can then access a specific symbol using a tuple as the key: `events[("<student_name>", "<group_name>")]`.

#### Attributes for Multi-Faceted Entities

Sometimes, an entity in your puzzle has several properties. A person might have a gender and an age; a car might have a color and a speed. The `attr` field lets you define these properties neatly.

```yaml
symbols:
  events:
    source:
    - names
    attr: # Each name will have a 'gender' and 'age' attribute.
    - gender
    - age
    type: # The type for each attribute, in the same order.
    - bool # True for male, False for female.
    - int
    desc: # A description for each attribute.
    - "{_names} is {'male' if _gender else 'female'}"
    - "{_names}'s age is {_age}"
```

This creates two symbols for each person. You can access them intuitively using the `.get()` method: `events["<student_name>"].get("gender")` and `events["<student_name>"].get("age")`.

#### From Dict to List: A Handy Shortcut

While symbols are structured like dictionaries, PuzzleClone offers shortcuts that let you treat them like lists. If a symbol set like `events` has only one source and one attribute, you can simply write `Sum(events)`, and PuzzleClone will automatically sum all the symbol values. If it has multiple attributes, you can get a list for a specific attribute using `events.get("<attr_name>")`.

### Creating Symbols from Other Symbols

This is where things get really interesting. PuzzleClone allows you to derive new symbols from symbols you've already defined. The simplest way is with a direct `formula`:

```yaml
symbols:
  events:
    ...
  # Creates a new symbol that is the sum of all symbols in 'events'.
  sum_events:
    formula: "Sum(events)"
```

But what about more complex scenarios where the derivation logic itself needs to be randomized?

#### Advanced Derivation: The Mystery Ore Puzzle

Consider this puzzle:
> During a geology class, a teacher presents an ore for identification.

> *   **Sroan says:** "It's not iron, and it's not copper."

> *   **Pasber says:** "It's not iron, but it is tin."

> *   **Ayu says:** "It's not tin, but it is iron."
>
> The teacher reveals: "Among you, one person made two correct statements, one person made two incorrect statements, and one person made one correct and one incorrect statement."
>
> Based on this, what is the ore?

> A. Copper

> B. Tin

> C. Iron

First, we define our base symbols: a Boolean for each ore type.

```yaml
symbols:
  stones_s:
    source:
    - stones # A var list like ['iron', 'copper', 'tin']
    type: Bool
    desc: "The ore is {_stones}"
```

The real challenge is representing the students' statements. Let's analyze them.

**Why are they symbols and not conditions?**
A condition is a fact that is always true. But here, we don't know if a student's statement is true or false—that's part of the puzzle! So, each statement's truthfulness is an *unknown* we need to solve for, making it a symbol.

**Why is each speech a "combination of two symbols"?**
The teacher's final clue evaluates each *part* of a student's statement separately ("one correct and one incorrect"). This means we can't just `And` the two clauses together. We need to treat each clause as its own sub-symbol.

To handle this, we can create a **multi-dimensional symbol**. Each student's speech will be a group of 2 symbols, where each symbol is a randomized logical expression.

```yaml
symbols:
  # ... stones_s from above ...
  speech_s:
    # We will draw from our 'stones_s' symbols and a boolean value.
    source:
    - stones_s
    - "[False, True]"
    # Create 'student_num' groups of these symbols (one for each student).
    domain: student_num
    # The key part: each group will have 2 dimensions (sub-symbols).
    dim: 2
    # The recipe for each sub-symbol: pick one ore `_sym[0]` and one boolean `_sym[1]`,
    # then form the expression `ore == boolean`.
    # e.g., stones_s['iron'] == False, which means "it's not iron".
    formula: _sym[0] == _sym[1]
    desc: "{students[_index]} says: \"It is {' ' if _sym[1] else 'not '}{get_p(_sym[0], 'stones')}\""
```

The result, `speech_s`, is a 2D list. You can access the symbol for the `j`-th clause of the `i`-th student's speech with `speech_s[i][j]`.

#### Derived Symbols with Multiple Templates: The Surgeon Puzzle

What if the statements in a puzzle don't all follow the same pattern?
> A patient needs surgery. There are four surgeons: A, B, C, and D.
> *   **Witness 1 says:** "C's success rate is lower than the other three."
> *   **Witness 2 says:** "C and D are better than A and B."
> *   **Witness 3 says:** "D is not the best."
> ...and so on.
> An old doctor says, "Of these six statements, only one is false."
> Who is the best surgeon?

Here, the statements have different logical structures. To handle this, PuzzleClone lets you define a list of `templates`. When generating a symbol, it will randomly pick one of these templates to use as its blueprint.

```yaml
symbols:
  # A boolean for each (doctor1, doctor2) pair, true if doctor1 is better than doctor2.
  is_better:
    source:
    - dnames # ['A', 'B', 'C', 'D']
    - dnames2 # another copy of ['A', 'B', 'C', 'D']
    type: Bool
  speeches_s:
    total: speech_num # The total number of speeches to generate.
    templates: # A list of possible statement structures.
    # Template 1: "X is worse than everyone else."
    - source:
      - dnames
      amount:
      - '1'
      formula: And([is_better[(p, _sym[0][0])] for p in dnames if p != _sym[0][0]])
      desc: "{snames[_index]} says: 'Dr. {_sym[0][0]}'s success rate is lower than the other {doctor_num - 1}.'"
    # Template 2: "X and Y are better than Z and W."
    - source:
      - dnames
      amount:
      - '4'
      formula: And(is_better[(_sym[0][0], _sym[0][2])], is_better[(_sym[0][1], _sym[0][2])],
        is_better[(_sym[0][0], _sym[0][3])], is_better[(_sym[0][1], _sym[0][3])])
      desc: "{snames[_index]} says: 'Drs. {_sym[0][0]} and {_sym[0][1]} are more skilled than {_sym[0][2]} and {_sym[0][3]}.'"
    # Template 3: "X is not the best."
    - source:
      - dnames
      formula: And([is_better[(p, _sym[0])] for p in dnames if p != _sym[0]])
      desc: "{snames[_index]} says: 'Dr. {_sym[0]} is not the best.'"
    # ... and so on for other templates
```

## Conditions

Think of `conditions` as the rulebook for your puzzle. They are logical assertions about the symbols that must be true for a solution to be valid. As covered in the [Quick Start](quickstart.md), they can be:

*   **Static Conditions**: Fixed rules that appear in every generated puzzle.
*   **Dynamic Conditions**: Rules that are randomly generated from a template, appearing a variable number of times.

**Note:** Just like derived symbols, dynamic conditions also support multi-template generation, giving you immense flexibility in creating varied rule sets.

## Queries

PuzzleClone supports two main types of questions: multiple-choice and open-ended (essay) questions. Every query has a `desc` field for its text. Here are the type-specific fields.

### Multiple-Choice Questions

*   `opt_num`: The number of options to generate (e.g., 5 for A-E).
*   `source`, `amount`: How to randomly select entities to form a candidate option.
*   `opt_formula`: The logical formula that an option must satisfy to be considered "correct".
*   `cond`: The condition for correctness.
    *   `'any'`: An option is correct if the `opt_formula` is true in **at least one** possible solution.
    *   `'all'`: An option is correct only if the `opt_formula` is true in **all** possible solutions.
*   `opt_text`: The text template for rendering an option. No need to add the prefix indices (e.g., "A.", "B.") as they will be automatically added.
*   `select_type`: Controls the question's goal.
    *   `true` (default): Asks the user to find the only **correct** choice.
    *   `false`: Asks the user to find the only **incorrect** choice.

### Essay Questions

*   `ans_formula`: The formula used to calculate the correct answer from the solution (e.g., `_value` in optimization problems).
*   `ans_text`: A template for how the answer should be rendered as a string.
*   `ans_assertion`: A final check. This is an assertion that the calculated answer must satisfy. If it fails, PuzzleClone will discard the current puzzle and try generating a new one from scratch. This is great for ensuring the final answer meets certain criteria (e.g., is a positive number).
## 教程文档 ends 


desc字段内部禁止使用任何英文引号，**desc中如果包含花括号 `{}` 但并非变量引用**，必须使用双花括号转义：`{{` 和 `}}`，如果引用的变量是类似字典这种包含花括号的和引号的，需要特殊处理下。 
ans_assertion,ans_formula万一使用引号只用单引号

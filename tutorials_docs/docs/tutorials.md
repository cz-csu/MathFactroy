This section allows you to learn the basic usages of PuzzleClone incrementally - starting from basic examples and gradually approaching more complicated concepts and techniques.


## Step 1: Find a seed puzzle
The very first thing is to find a seed puzzle based on which we are going to adapt and batch produce. We will start from the following example:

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
```

This seed puzzle illustrates a very classical [Boolean Satisfiability Problem](https://en.wikipedia.org/wiki/Boolean_satisfiability_problem) (SAT). There are many directions where the puzzle can be adapted to form a new puzzle. For instance, we can modify:

- the number of all students and selected students
- the students' names
- the mentioned students in the selection conditions
- the number of conditions of each structure
- the number and contents of the options

With PuzzleClone, you can batch produce puzzles with all the above parameters modified in a simultaneous, controlled way. *Specification files* are files that illustrate the configurations of such generation. Next, we will introduce how to build a specification file.

## Step 2: Constructing a specification file
PuzzleClone's specifications files are organized using a carefully designed domain-specific language (DSL) that is capable of controling the generation workflow in a detailed and accurate way. In this section, we won't introduce all the components here. To automatically generate puzzles based on the above seed puzzle, we only need to use the following fields:
- `defined_vars`: Native parameters in puzzles that can be varied during the generation. E.g., the number of all students and selected students.
- `derived_vars`: Variables that can be derived from internal operators or `defined_vars`. E.g., the names of the students
- `defined_symbols`: Symbols representing the unknown values in the puzzle

{
    "defined_vars": {
        "p_num": {
            "type": "int",
            "domain": "[6, 12]"
        },
        "select_num": {
            "type": "int",
            "domain": "[p_num // 2 - 1, p_num // 2 + 1]"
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
    "derived_symbols": {

    },
    "base_conditions": {
        "base": {
            "formula": "gen_event_count_condition(events, 'equal', select_num)",
            "desc": "将选派{select_num}个人参加毕业典礼"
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
            "amount": ["select_num"],
            "cond": "any",
            "opt_formula": "sum([get_value(_model, _opt[0][i]) for i in range(select_num)]) == select_num",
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
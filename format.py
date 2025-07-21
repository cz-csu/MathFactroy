import json

def format_json(input_json):
    parsed_json = json.loads(input_json)
    
    def custom_format(obj):
        if isinstance(obj, list):
            return '[' + ', '.join(map(str, obj)) + ']'
        elif isinstance(obj, dict):
            return {k: custom_format(v) for k, v in obj.items()}
        else:
            return obj

    formatted_json = custom_format(parsed_json)
    
    return json.dumps(formatted_json, indent=4, ensure_ascii=False)

# 示例用法
input_json = '''
{"problem": "一个酒商有9桶葡萄酒和啤酒，容量分别为：1加仑,2加仑,3加仑,4加仑,5加仑,6加仑,8加仑,29加仑,30加仑。有8个桶里装着葡萄酒，1个桶里装着啤酒，第一位顾客买了1桶葡萄酒，第二位顾客购买的葡萄酒是第一位顾客的2倍。没有葡萄酒剩余。\\n哪一个桶里装的是啤酒？（整桶卖）请回答正确选项对应的字母。\\nA. 5\\nB. 3\\nC. 6\\nD. 1\\n", "answer": "D", "parameters": {"cond_num": 7, "sym_num": 9, "sym_type": ["int"]}, "config": {"wine_num": 9, "beer_num": 1, "bought_wine_of_first_customer": 1, "vol_times": 2, "wines": ["A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "A9"], "_sol_id": 0, "vol": [1, 2, 3, 4, 5, 6, 8, 29, 30], "_queries": {"q1": {"pool": [[["__4__"]], [["__2__"]], [["__5__"]], [["__0__"]]]}}}}
'''

formatted_output = format_json(input_json)
print(formatted_output)
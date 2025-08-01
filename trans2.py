import os
import json
import yaml
import sys
from yaml import Dumper
from yaml.resolver import BaseResolver

def convert(directory_path):
    """
    Recursively converts all .json files in a given directory (and subdirectories) to .yaml files.
    The resulting .yaml files are saved in the same directory as the original .json files.

    :param directory_path: Root directory to search for .json files.
    """
    for root, _, files in os.walk(directory_path):
        for file in files:
            if file.endswith(".json"):
                json_file_path = os.path.join(root, file)
                with open(json_file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # sort the keys in data in the following order: custom_operator, variables, symbols, conditions, calc_solution, max_solution, post_generation, optimize, queries, desc
                    # Note that some keys may not be present in the data
                    sorted_data = {
                        "custom_operator": data.get("custom_operator"),
                        "variables": data.get("variables"),
                        "symbols": data.get("symbols"),
                        "conditions": data.get("conditions"),
                        "calc_solution": data.get("calc_solution"),
                        "max_solution": data.get("max_solution"),
                        "post_generation": data.get("post_generation"),
                        "optimize": data.get("optimize"),
                        "queries": data.get("queries"),
                        "desc": data.get("desc")
                    }
                    # Remove None values from sorted_data
                    sorted_data = {k: v for k, v in sorted_data.items() if v is not None}
                    data = {**sorted_data, **{k: v for k, v in data.items() if k not in sorted_data}}
                with open(json_file_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    # Replace 'directory_path' with your target directory
    directory_path = "specs-mark"
    convert(directory_path)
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
                if "vars" in data:
                    data["variables"] = data.pop("vars")
                    if "custom_operator" in data:
                        data = {"custom_operator": data.get("custom_operator"), "variables": data["variables"], **{k: v for k, v in data.items() if k not in ["variables", 'custom_operator']}}
                    else:
                        data = {"variables": data["variables"], **{k: v for k, v in data.items() if k != "variables"}}
                with open(json_file_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    # Replace 'directory_path' with your target directory
    directory_path = "cases"
    convert(directory_path)
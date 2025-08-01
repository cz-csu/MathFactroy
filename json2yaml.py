import os
import json
import yaml
import sys
from yaml import Dumper
from yaml.resolver import BaseResolver


class NoQuoteYAML(Dumper):
    """
    Custom YAML Dumper to avoid adding quotes to strings unless necessary.
    Strings will not have quotes unless required by YAML syntax.
    """
    def represent_scalar(self, tag, value, style=None):
        if tag == BaseResolver.DEFAULT_SCALAR_TAG:
            if isinstance(value, str):
                # 需要加引号的情况（包含特殊字符或可能歧义）
                if len(value):
                    if value[0] in "':{[" or any(c in value for c in "\n\t"):
                        style = '"'
                    elif value[0] in '"':
                        style = "'"
                else:
                    style = '"'
        return super().represent_scalar(tag, value, style)


def convert_json_to_yaml(json_path, yaml_path):
    """
    Converts a JSON file to a YAML file, preserving key order and avoiding unnecessary quotes.

    :param json_path: Path to the input JSON file.
    :param yaml_path: Path to the output YAML file.
    """
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        with open(yaml_path, 'w', encoding='utf-8') as f:
            yaml.dump(
                data,
                f,
                Dumper=NoQuoteYAML,
                allow_unicode=True,
                sort_keys=False
            )
        print(f"Successfully converted: {json_path} -> {yaml_path}")
    except Exception as e:
        print(f"Failed to convert {json_path}: {str(e)}", file=sys.stderr)
        sys.exit(1)


def convert_yaml_to_json(yaml_path, json_path):
    """
    Converts a YAML file to a JSON file.

    :param yaml_path: Path to the input YAML file.
    :param json_path: Path to the output JSON file.
    """
    try:
        with open(yaml_path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"Successfully converted: {yaml_path} -> {json_path}")
    except Exception as e:
        print(f"Failed to convert {yaml_path}: {str(e)}", file=sys.stderr)
        sys.exit(1)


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

                # Skip specific files based on conditions
                if "seed_question" in json_file_path or "spec" not in json_file_path:
                    continue

                yaml_file_path = os.path.splitext(json_file_path)[0] + ".yaml"

                try:
                    convert_json_to_yaml(json_file_path, yaml_file_path)
                except Exception as e:
                    print(f"Failed to convert {json_file_path}: {e}")


if __name__ == "__main__":
    # Replace 'directory_path' with your target directory
    directory_path = "specs-mark"
    convert(directory_path)
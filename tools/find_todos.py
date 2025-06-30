#! /usr/bin/env python
# pylint: skip-file
# flake8: noqa
# type: ignore

import os
from pathlib import Path
import re
import subprocess


def find_todos(directory) -> list[str, str]:
    todos = []
    todo_pattern = re.compile(r"#\s*(TODO|NOTE|FIXME|BUG)")

    for root, _, files in os.walk(directory):
        for file in files:
            if not file.endswith(".py"):
                continue
            if file.endswith(".py"):
                file_path = os.path.join(root, file)
                with open(file_path, "r", encoding="utf-8") as f:
                    for line_num, line in enumerate(f, start=1):
                        if match := todo_pattern.search(line):
                            todos.append(
                                (
                                    f"{file_path}:{line_num}".strip(),
                                    line[match.start() + 1 :].strip(),
                                )
                            )

    return todos


def write_todos_to_file(todos, output_file):
    with open(output_file, "w", encoding="utf-8") as f:
        for todo in todos:
            f.write(f"{todo[0]}: {todo[1]}\n")


def convert_to_issue_title(todo) -> (str, str):
    title = todo[1].replace(":", "").strip()
    title = title.split(" ")
    tag = title[0].strip().lower()
    title = "-".join(title[1:]).strip().lower()
    title = title.replace("#", "").strip()
    title = title.replace("---", "_-_")
    return tag, title


if __name__ == "__main__":
    directory_to_search = "cadicalc"  # Change this to the directory you want to search
    output_file_path = "reports/todos.txt"
    print(f"Searching for TODOs in {directory_to_search}")
    todos = find_todos(directory_to_search)
    write_todos_to_file(todos, output_file_path)

    # generate issue titles
    # dir = Path(os.getcwd()) / ".."
    # os.chdir(dir)
    for todo in todos:
        body = todo
        title = convert_to_issue_title(todo)
        print(f"{todo[0]}\n\t\t{todo[1]}")

        # create_issue_script = "./scripts/tasks.py"
        # try:
        #     out = subprocess.Popen(
        #         [
        #             "python",
        #             create_issue_script,
        #             "add",
        #             title[0],
        #             title[1],
        #             "--body",
        #             f"{body[0]}: {body[1]}",
        #             "--state",
        #             "Todo",
        #         ],
        #         stdout=subprocess.PIPE,
        #         stderr=subprocess.PIPE,
        #     )
        #     print(out.stdout.read().decode("utf-8"), end="")
        #     print(out.stderr.read().decode("utf-8"), end="")
        #     out.wait()
        # except Exception as e:
        #     raise e

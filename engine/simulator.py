# (not used directly in GUI but needed for project completeness)

import random
from engine.parser import get_next_scene


def run_simulation(scene_name, case_dict, history):
    if scene_name not in case_dict:
        print("Scene not found.")
        return

    print("\n----------------------------")

    description = []
    choices = []

    for line in case_dict[scene_name]:
        if ":" in line and "->" in line:
            choices.append(line)
        else:
            description.append(line)

    for line in description:
        print(line)

    if scene_name.startswith("SUCCESS"):
        print("\nSUCCESS")
        return
    elif scene_name.startswith("FAIL"):
        print("\nFAILURE")
        return

    random.shuffle(choices)

    for i, choice in enumerate(choices, 1):
        text = choice.split("->")[0].split(":", 1)[1].strip()
        print(f"{i}: {text}")

    user_input = input("Enter choice: ")
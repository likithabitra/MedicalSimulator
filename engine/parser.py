def parse_case(data):
    sections = data.split("\n---\n")
    case_dict = {}

    for section in sections:
        lines = section.strip().split("\n")
        key = lines[0].strip()
        case_dict[key] = lines[1:]

    return case_dict


def get_next_scene(choice_line):
    if "->" in choice_line:
        return choice_line.split("->")[1].strip()
    return None
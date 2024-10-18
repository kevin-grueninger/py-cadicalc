"""Utility functions for the cadicalc package."""


def flatten_list(nested_list: list) -> list:
    """Flatten a list of lists recursively."""
    flattened_list = []
    for v in nested_list:
        if isinstance(v, list):
            flattened_list.extend(flatten_list(v))
        else:
            flattened_list.append(v)
    return flattened_list


def flatten_dict_to_list(d: dict) -> list:
    """Flatten a dictionary to a list of values recursively."""
    flattened_list = []
    for v in d.values():
        if isinstance(v, dict):
            flattened_list.extend(flatten_dict_to_list(v))
        else:
            flattened_list.append(v)
    return flattened_list

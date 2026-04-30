# logic_20_18.py
import random

def shuffle_list(seq):
    """
    Return a new list that is a random permutation of seq.
    Does not modify the input sequence in place.
    """
    lst = list(seq)
    random.shuffle(lst)
    return lst

def pick_family(*args, **kwargs):
    """
    Placeholder function to satisfy the synthesizer's import requirement.
    Not used by the current YAML spec.
    """
    return None
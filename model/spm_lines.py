"""A SentencePiece max_sentence_length that keeps every line of the training text.

SentencePiece's default, 4,192 bytes, silently skips longer lines; a Hebrew
document of more than about 2,100 letters on one line is one. Standard library
only, so training code can use it without importing anything else.
"""


def max_sentence_length(text_files):
    longest = 0
    for path in text_files:
        with open(path, "rb") as f:
            longest = max([longest] + [len(line.rstrip(b"\r\n")) for line in f])
    return max(4192, longest + 1)

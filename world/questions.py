"""Train the small English topic classifier for the standalone dashboard."""
import json
from pathlib import Path
import re

import numpy as np

ROOT = Path(__file__).resolve().parent
IGNORE = set("""a an and any are as at be can could did do does every give had have how i in is it
its me much many my number of on or our should still that the there these they this to two us was
we were what when where which who will with would you world food hunger results""".split())
EXAMPLES = {
    "found": [
        "how many rises did it find", "what did we catch", "which warnings came true",
        "how many events were detected", "number of cases found", "how many caught",
        "true positives", "confirmed predictions", "how much did it detect",
        "were the warnings correct or right", "what was the hit rate", "give me the confirmed count",
    ],
    "missed": [
        "what did it miss", "how many increases went undetected", "which cases were missed",
        "rises we failed to spot", "how many slipped through", "false negatives",
        "how much was overlooked", "how many did we miss", "missed warnings",
        "how many cases did it fail to catch", "undetected rises", "what escaped detection",
        "did we overlook anything", "how many went unnoticed",
    ],
    "false": [
        "how many false alarms", "what was incorrect", "false positives", "were any alerts wrong",
        "how many bad predictions", "warnings that did not come true", "wrong alerts",
        "how many unnecessary flags", "how many were mistakes", "incorrect warnings",
        "flags without a rise", "how often did it cry wolf",
    ],
    "unknown": [
        "are there unknown outcomes", "how many unverified warnings", "how many unconfirmed flags",
        "which alerts could not be checked", "how many results are uncertain",
        "what could we not verify", "unresolved cases", "how many are still unknown",
        "were all flagged outcomes known", "did we confirm every warning", "unverified alerts",
        "how many results are missing",
    ],
    "coverage": [
        "what about missing histories", "who is left out", "how many lack records",
        "what if a place lacks hunger data", "places without food history",
        "how many new places did we reach", "gaps in coverage", "missing hunger data",
        "what happens without historical data", "how many reviews were set aside",
        "how many slots went to places with no history", "who was excluded",
    ],
    "change": [
        "what changed", "compare to the original", "is this any better", "what is the difference",
        "how did we do versus the usual model", "which one wins", "was there an improvement",
        "how much did it improve", "compare the two methods", "what did we gain or lose",
        "did we find more cases", "how does it compare with the baseline", "what is the net change",
        "how different are the methods", "relative to baseline",
    ],
    "limits": [
        "can I trust this", "are we sure", "is it reliable", "how certain are we",
        "can this prove a benefit", "what are the limits", "could missing outcomes change the answer",
        "can the conclusion reverse", "is the advantage guaranteed", "how confident should we be",
        "what is the worst case", "what is the best case", "can we prove success",
    ],
    "method": [
        "how does this model work", "what is the selected method", "explain the algorithm",
        "how do we choose reviews", "what information is used", "what inputs does it need",
        "which signals does it use", "how are records ranked", "explain the approach",
        "how do the trees work", "what does reserve mean", "how is it trained", "what is this model using",
        "describe how it works", "how do you select the reviews",
    ],
}


def train():
    from sklearn.linear_model import LogisticRegression
    texts = [(label, set(re.findall("[a-z]+", phrase))) for label, examples in EXAMPLES.items()
             for phrase in examples]
    words = sorted(set().union(*(tokens for _, tokens in texts)) - IGNORE)
    x = np.array([[word in tokens for word in words] for _, tokens in texts], dtype=float)
    y = [label for label, _ in texts]
    model = LogisticRegression(C=20, max_iter=1000, tol=1e-8).fit(x, y)
    return dict(labels=model.classes_.tolist(), words=words, weights=model.coef_.round(5).tolist(),
                bias=model.intercept_.round(5).tolist())


if __name__ == "__main__":
    (ROOT / "questions.json").write_text(json.dumps(train(), separators=(",", ":"))+"\n", encoding="utf-8")

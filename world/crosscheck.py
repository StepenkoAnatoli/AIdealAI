"""Optional second fit using scikit-learn 1.8. Tested separately from the NumPy run."""
from unittest.mock import patch

import numpy as np
from sklearn.linear_model import LogisticRegression

import replay
import contextlib
import io
import hunger


def verify():
    original = replay.fit
    differences = []

    def compare(x, y):
        reference = original(x, y)
        if y.all() or not y.any():
            return reference  # fixed, tied score rather than a fitted classifier
        design = x.copy()
        # Intercept penalty 4/20^2 = 0.01. Match the NumPy objective.
        design[:, -1] *= 20
        alt = LogisticRegression(C=.25, fit_intercept=False, max_iter=500,
                                 tol=1e-10, solver="newton-cholesky").fit(design, y)
        coef = alt.coef_[0].copy()
        coef[-1] *= 20
        differences.append(np.max(np.abs(coef-reference)))
        return coef

    data = replay.releases()
    expected = replay.audit(data)
    with contextlib.redirect_stdout(io.StringIO()):
        candidate = hunger.run()
    with patch.object(replay, "fit", compare):
        actual = replay.audit(data)
        with contextlib.redirect_stdout(io.StringIO()):
            alternate = hunger.run()
    if actual != expected or candidate != alternate or max(differences) > 1e-6:
        raise AssertionError("Check solver agreement and ties before reporting.")
    print(f"{len(differences)} independent refits, largest coefficient difference "
          f"{max(differences):.3g}. All aggregate results match.")


if __name__ == "__main__":
    verify()

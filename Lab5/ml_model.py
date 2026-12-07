import math


class GaussianIrisModel:
    """Mô hình phân loại Gaussian Naive Bayes thuần Python (tương thích predict / predict_proba)."""

    def __init__(self) -> None:
        self.classes_: list[int] = []
        self.means_: dict[int, list[float]] = {}
        self.vars_: dict[int, list[float]] = {}
        self.priors_: dict[int, float] = {}

    def fit(self, X: list[list[float]], y: list[int]) -> "GaussianIrisModel":
        n_samples = len(X)
        n_features = len(X[0])
        self.classes_ = sorted(set(y))

        for cls in self.classes_:
            rows = [row for row, label in zip(X, y) if label == cls]
            count = len(rows)
            self.priors_[cls] = count / n_samples
            means = [sum(row[j] for row in rows) / count for j in range(n_features)]
            variances = [
                max(sum((row[j] - means[j]) ** 2 for row in rows) / count, 1e-6)
                for j in range(n_features)
            ]
            self.means_[cls] = means
            self.vars_[cls] = variances
        return self

    def _log_likelihood(self, sample: list[float], cls: int) -> float:
        log_prob = math.log(self.priors_[cls])
        for x_j, mean_j, var_j in zip(sample, self.means_[cls], self.vars_[cls]):
            log_prob += -0.5 * math.log(2.0 * math.pi * var_j)
            log_prob += -((x_j - mean_j) ** 2) / (2.0 * var_j)
        return log_prob

    def predict_proba(self, X: list[list[float]]) -> list[list[float]]:
        results: list[list[float]] = []
        for sample in X:
            log_scores = [self._log_likelihood(sample, cls) for cls in self.classes_]
            max_score = max(log_scores)
            exps = [math.exp(s - max_score) for s in log_scores]
            total = sum(exps)
            results.append([e / total for e in exps])
        return results

    def predict(self, X: list[list[float]]) -> list[int]:
        probas = self.predict_proba(X)
        return [
            self.classes_[max(range(len(self.classes_)), key=lambda idx: row[idx])]
            for row in probas
        ]

from pathlib import Path
import joblib
from ml_model import GaussianIrisModel

# Dữ liệu mẫu đại diện 3 loài hoa Iris (Setosa=0, Versicolor=1, Virginica=2)
IRIS_SAMPLES = [
    # Setosa (0)
    ([5.1, 3.5, 1.4, 0.2], 0), ([4.9, 3.0, 1.4, 0.2], 0), ([4.7, 3.2, 1.3, 0.2], 0),
    ([4.6, 3.1, 1.5, 0.2], 0), ([5.0, 3.6, 1.4, 0.2], 0), ([5.4, 3.9, 1.7, 0.4], 0),
    ([4.6, 3.4, 1.4, 0.3], 0), ([5.0, 3.4, 1.5, 0.2], 0), ([4.4, 2.9, 1.4, 0.2], 0),
    ([4.9, 3.1, 1.5, 0.1], 0), ([5.4, 3.7, 1.5, 0.2], 0), ([4.8, 3.4, 1.6, 0.2], 0),
    # Versicolor (1)
    ([7.0, 3.2, 4.7, 1.4], 1), ([6.4, 3.2, 4.5, 1.5], 1), ([6.9, 3.1, 4.9, 1.5], 1),
    ([5.5, 2.3, 4.0, 1.3], 1), ([6.5, 2.8, 4.6, 1.5], 1), ([5.7, 2.8, 4.5, 1.3], 1),
    ([6.3, 3.3, 4.7, 1.6], 1), ([4.9, 2.4, 3.3, 1.0], 1), ([6.6, 2.9, 4.6, 1.3], 1),
    ([5.2, 2.7, 3.9, 1.4], 1), ([5.0, 2.0, 3.5, 1.0], 1), ([5.9, 3.0, 4.2, 1.5], 1),
    # Virginica (2)
    ([6.3, 3.3, 6.0, 2.5], 2), ([5.8, 2.7, 5.1, 1.9], 2), ([7.1, 3.0, 5.9, 2.1], 2),
    ([6.3, 2.9, 5.6, 1.8], 2), ([6.5, 3.0, 5.8, 2.2], 2), ([7.6, 3.0, 6.6, 2.1], 2),
    ([4.9, 2.5, 4.5, 1.7], 2), ([7.3, 2.9, 6.3, 1.8], 2), ([6.7, 2.5, 5.8, 1.8], 2),
    ([7.2, 3.6, 6.1, 2.5], 2), ([6.5, 3.2, 5.1, 2.0], 2), ([6.4, 2.7, 5.3, 1.9], 2),
]

TARGET_NAMES = ["setosa", "versicolor", "virginica"]
FEATURE_NAMES = [
    "sepal length (cm)",
    "sepal width (cm)",
    "petal length (cm)",
    "petal width (cm)",
]


def train_and_save_model() -> Path:
    """Huấn luyện mô hình phân loại hoa Iris và lưu vào thư mục models/."""
    X = [features for features, _ in IRIS_SAMPLES]
    y = [label for _, label in IRIS_SAMPLES]

    model = GaussianIrisModel().fit(X, y)

    models_dir = Path(__file__).resolve().parent / "models"
    models_dir.mkdir(parents=True, exist_ok=True)
    model_path = models_dir / "iris_model.joblib"

    bundle = {
        "model": model,
        "target_names": TARGET_NAMES,
        "feature_names": FEATURE_NAMES,
    }
    joblib.dump(bundle, model_path)
    print(f"Model saved successfully to: {model_path}")
    return model_path


if __name__ == "__main__":
    train_and_save_model()

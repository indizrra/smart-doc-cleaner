from __future__ import annotations

from pathlib import Path

import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report


FEATURES = [
    "length",
    "word_count",
    "uppercase_ratio",
    "ends_with_period",
    "starts_with_numbering",
    "bold_ratio",
    "avg_font_size",
    "is_first_10",
]

ALLOWED_LABELS = ["BODY", "H1", "H2", "H3"]


def main():
    data_path = Path("data/labeled_paragraphs.csv")
    if not data_path.exists():
        print("Dataset not found.")
        print("Run: python -m scripts.make_dataset")
        return

    df = pd.read_csv(data_path)

    # keep only labels we want
    df = df[df["label"].isin(ALLOWED_LABELS)].copy()
    if df.empty:
        print("No usable rows after filtering labels.")
        print(f"Allowed labels: {ALLOWED_LABELS}")
        return

    # features + target
    X = df[FEATURES].astype(float)
    y = df["label"].astype(str)

    # ---- handle rare classes (stratify requires >=2 samples per class) ----
    counts = y.value_counts()
    rare = counts[counts < 2].index.tolist()
    if rare:
        print(f"[warn] Dropping rare classes (<2 samples): {rare}")
        keep_mask = ~y.isin(rare)
        X = X.loc[keep_mask]
        y = y.loc[keep_mask]

    # after dropping, ensure we still have data
    if len(y) < 10 or y.nunique() < 2:
        print("[warn] Not enough data/classes to train a meaningful classifier.")
        print("Try adding more DOCX samples and regenerate labels.")
        print("Current label counts:")
        print(y.value_counts())
        return

    counts2 = y.value_counts()
    use_stratify = (counts2.min() >= 2) and (counts2.nunique() > 1)

    print("Label counts used for training:")
    print(counts2)
    print(f"Stratify split: {use_stratify}")

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y if use_stratify else None
    )

    pipeline = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", LogisticRegression(
            max_iter=3000,
            class_weight="balanced",
            n_jobs=None
        )),
    ])

    pipeline.fit(X_train, y_train)
    pred = pipeline.predict(X_test)

    print("\n=== Classification Report ===")
    print(classification_report(y_test, pred, digits=4))

    out_dir = Path("models")
    out_dir.mkdir(exist_ok=True)

    model_path = out_dir / "paragraph_type_model.joblib"
    joblib.dump(pipeline, model_path)
    print(f"\nSaved model: {model_path}")


if __name__ == "__main__":
    main()

"""用固定留出集比较基线与交叉验证选出的模型。数据集均随 scikit-learn 提供。"""
from sklearn.datasets import load_wine, load_iris, load_breast_cancer, load_diabetes
from sklearn.dummy import DummyClassifier, DummyRegressor
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import f1_score, mean_absolute_error
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

DATASETS = {"iris": load_iris, "wine": load_wine,
            "breast_cancer": load_breast_cancer, "diabetes": load_diabetes}


def evaluate(x, y, *, regression=False):
    train_x, test_x, train_y, test_y = train_test_split(
        x, y, test_size=0.25, random_state=42, stratify=None if regression else y)
    # 先留出测试集，再在每个训练折内拟合标准化参数。
    if regression:
        baseline = DummyRegressor(strategy="median")
        model = make_pipeline(StandardScaler(), Ridge())
        grid = {"ridge__alpha": [0.1, 1.0, 10., 100.]}
        scoring, metric = "neg_mean_absolute_error", "MAE"
        score = mean_absolute_error
    else:
        baseline = DummyClassifier(strategy="most_frequent")
        model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000))
        grid = {"logisticregression__alpha": [100., 10., 1., 0.1]}
        scoring, metric = "f1_macro", "macro F1"

        def score(actual, predicted):
            return f1_score(actual, predicted, average="macro", zero_division=0)

    baseline.fit(train_x, train_y)
    search = GridSearchCV(model, grid, scoring=scoring, cv=5, error_score="raise")
    search.fit(train_x, train_y)
    return dict(metric=metric, train=len(train_y), test=len(test_y),
                baseline=float(score(test_y, baseline.predict(test_x))),
                cv=float(-search.best_score_ if regression else search.best_score_),
                holdout=float(score(test_y, search.predict(test_x))),
                parameter=next(iter(search.best_params_.values())))


if __name__ == "__main__":
    for name, loader in DATASETS.items():
        x, y = loader(return_X_y=True)
        row = evaluate(x, y, regression=name == "diabetes")
        print(name, "{metric} | {train}/{test} | baseline {baseline:.4f} | CV {cv:.4f} | "
              "test {holdout:.4f} | parameter {parameter:g}".format(**row))

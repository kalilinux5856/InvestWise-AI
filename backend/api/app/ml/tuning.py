from sklearn.model_selection import (
    GridSearchCV,
    TimeSeriesSplit,
)


class ModelTuner:

    @staticmethod
    def tune(model, X, y):

        params = {

            "n_estimators": [100, 300, 500],

            "max_depth": [5, 10, 20, None],

            "min_samples_split": [2, 5, 10],

            "min_samples_leaf": [1, 2, 4],

            "max_features": ["sqrt", "log2"],

            "bootstrap": [True, False],
        }

        tscv = TimeSeriesSplit(
            n_splits=5
        )

        search = GridSearchCV(

            estimator=model,

            param_grid=params,

            cv=tscv,

            scoring="f1_weighted",

            n_jobs=-1,

            verbose=2,

            refit=True,
        )

        search.fit(
            X,
            y
        )

        print("\nBest Parameters:")
        print(search.best_params_)

        print("\nBest Score:")
        print(search.best_score_)

        return search.best_estimator_

import pandas as pd
import numpy as np

from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)


def prepare_ml_dataset(laps):

    required_columns = [
        "driver_number",
        "lap_number",
        "lap_duration"
    ]

    if not all(
        col in laps.columns
        for col in required_columns
    ):
        return pd.DataFrame()

    data = laps.copy()

    for col in required_columns:
        data[col] = pd.to_numeric(
            data[col],
            errors="coerce"
        )

    data = data.dropna(
        subset=required_columns
    )

    data = data[
        data["lap_duration"] > 0
    ]

    data = data.sort_values(
        ["driver_number", "lap_number"]
    )

    # Use the previous recorded lap
    data["previous_lap_time"] = (
        data.groupby("driver_number")
        ["lap_duration"].shift(1)
    )

    data["previous_lap_number"] = (
        data.groupby("driver_number")
        ["lap_number"].shift(1)
    )

    # Ensure consecutive lap records
    data = data[
        data["lap_number"]
        - data["previous_lap_number"] == 1
    ]

    if "is_pit_out_lap" in data.columns:

        data = data[
            data["is_pit_out_lap"] != True
        ]

    data = data.dropna(
        subset=["previous_lap_time"]
    )

    return data.reset_index(drop=True)


def train_models(laps):

    data = prepare_ml_dataset(laps)

    if len(data) < 30:
        raise ValueError(
            "Insufficient lap records for training."
        )

    # Chronological split by lap number
    cutoff = data["lap_number"].quantile(0.8)

    train = data[data["lap_number"] <= cutoff]
    test = data[data["lap_number"] > cutoff]

    if len(train) < 20 or len(test) < 2:
        raise ValueError(
            "Insufficient training or testing data."
        )

    features = [
        "driver_number",
        "lap_number",
        "previous_lap_time"
    ]

    X = data[features].copy()

    # Encode driver identifiers
    X["driver_number"] = (
        X["driver_number"].astype(str)
    )

    X = pd.get_dummies(
        X,
        columns=["driver_number"],
        dtype=float
    )

    X_train = X.loc[train.index]
    X_test = X.loc[test.index]

    y_train = train["lap_duration"]
    y_test = test["lap_duration"]

    models = {
        "Linear Regression": LinearRegression(),

        "Random Forest": RandomForestRegressor(
            n_estimators=100,
            max_depth=8,
            random_state=42,
            n_jobs=1
        )
    }

    results = {}

    # Simple benchmark
    baseline = test["previous_lap_time"]

    results["Previous Lap Baseline"] = {
        "MAE": mean_absolute_error(
            y_test, baseline
        ),
        "RMSE": np.sqrt(
            mean_squared_error(y_test, baseline)
        ),
        "R2": r2_score(y_test, baseline),
        "predictions": baseline.to_numpy()
    }

    for name, model in models.items():

        model.fit(X_train, y_train)

        predictions = model.predict(X_test)

        results[name] = {
            "model": model,
            "MAE": mean_absolute_error(
                y_test, predictions
            ),
            "RMSE": np.sqrt(
                mean_squared_error(
                    y_test, predictions
                )
            ),
            "R2": r2_score(
                y_test, predictions
            ),
            "predictions": predictions
        }

    return {
        "results": results,
        "actual": y_test.to_numpy(),
        "test_data": test,
        "features": X.columns.tolist(),
        "training_samples": len(train),
        "testing_samples": len(test)
    }


def get_feature_importance(output):

    results = output["results"]

    if "Random Forest" not in results:
        return pd.DataFrame()

    model = results["Random Forest"]["model"]

    features = output["features"]

    importance = model.feature_importances_

    data = pd.DataFrame({
        "Feature": features,
        "Importance": importance
    })

    # Combine one-hot encoded driver features

    data["Feature"] = data["Feature"].apply(
        lambda x: "Driver Identity"
        if x.startswith("driver_number_")
        else x
    )

    data = data.groupby(
        "Feature",
        as_index=False
    )["Importance"].sum()

    # Readable feature names

    data["Feature"] = data["Feature"].replace({
        "lap_number": "Lap Number",
        "previous_lap_time": "Previous Lap Time"
    })

    # Convert importance to percentage

    data["Importance"] = (
        data["Importance"] * 100
    )

    return data.sort_values(
        "Importance",
        ascending=False
    ).reset_index(drop=True)


def get_prediction_data(output, model_name):

    if model_name not in output["results"]:
        return pd.DataFrame()

    data = output["test_data"].copy()

    data["Actual"] = output["actual"]

    data["Predicted"] = (
        output["results"][model_name]
        ["predictions"]
    )

    data["Residual"] = (
        data["Actual"] - data["Predicted"]
    )

    data["Absolute_Error"] = (
        data["Residual"].abs()
    )

    return data.sort_values(
        ["driver_number", "lap_number"]
    ).reset_index(drop=True)


def calculate_residual_statistics(data):

    if data.empty:
        return None

    residuals = data["Residual"]
    errors = data["Absolute_Error"]

    return {
        "mean_residual": residuals.mean(),

        "median_residual": residuals.median(),

        "std_residual": residuals.std(),

        "maximum_error": errors.max(),

        "minimum_error": errors.min(),

        "mean_absolute_error": errors.mean(),

        "within_half_second": (
            (errors <= 0.5).mean() * 100
        ),

        "within_one_second": (
            (errors <= 1.0).mean() * 100
        ),

        "within_two_seconds": (
            (errors <= 2.0).mean() * 100
        ),

        "total_predictions": len(data)
    }

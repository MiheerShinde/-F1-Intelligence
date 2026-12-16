
import streamlit as st
import pandas as pd
import plotly.express as px

from ml_engine import (
    train_models,
    get_feature_importance,
    get_prediction_data
)

import plotly.graph_objects as go



def render_ml_dashboard(laps):

    st.header("🧠 ML Analytics Lab")

    st.caption(
        "Historical lap time prediction "
        "using Machine Learning"
    )

    if laps.empty:
        st.warning("No lap data available.")
        return

    # Identify the current race dataset
    dataset_key = int(
        pd.util.hash_pandas_object(
            laps, index=True
        ).sum()
    )

    if st.session_state.get(
        "ml_dataset_key"
    ) != dataset_key:

        st.session_state.pop(
            "ml_results", None
        )

        st.session_state["ml_dataset_key"] = (
            dataset_key
        )

    st.info(
        "Train regression models using "
        "historical lap records and evaluate "
        "their performance on later laps."
    )

    if st.button(
        "🚀 Train ML Models",
        key="train_ml_models"
    ):

        with st.spinner(
            "Preparing dataset and training models..."
        ):

            try:

                output = train_models(laps)

                st.session_state[
                    "ml_results"
                ] = output

                st.success(
                    "Models trained successfully!"
                )

            except Exception as e:

                st.error(
                    f"Training failed: {e}"
                )

                return

    if "ml_results" not in st.session_state:

        st.info(
            "Click Train ML Models to begin."
        )

        return

    output = st.session_state["ml_results"]

    results = output["results"]

    # Dataset overview

    st.subheader("Dataset Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Training Samples",
        output["training_samples"]
    )

    col2.metric(
        "Testing Samples",
        output["testing_samples"]
    )

    col3.metric(
        "Input Features",
        len(output["features"])
    )

    st.divider()

    # Model selection

    st.subheader("Model Evaluation")

    selected_model = st.selectbox(
        "Select Machine Learning Model",
        list(results.keys()),
        key="ml_model_selection"
    )

    model_result = results[selected_model]

    m1, m2, m3 = st.columns(3)

    m1.metric(
        "MAE",
        f"{model_result['MAE']:.3f} s"
    )

    m2.metric(
        "RMSE",
        f"{model_result['RMSE']:.3f} s"
    )

    m3.metric(
        "R² Score",
        f"{model_result['R2']:.3f}"
    )

    st.divider()

    # Model comparison table

    st.subheader("Model Performance Comparison")

    comparison = pd.DataFrame([
        {
            "Model": name,
            "MAE": values["MAE"],
            "RMSE": values["RMSE"],
            "R2": values["R2"]
        }
        for name, values in results.items()
    ])

    comparison = comparison.sort_values("MAE")

    st.dataframe(
        comparison.round(3),
        use_container_width=True,
        hide_index=True
    )

    # Error comparison chart

    fig = px.bar(
        comparison,
        x="Model",
        y=["MAE", "RMSE"],
        barmode="group",
        template="plotly_dark",
        title="Prediction Error Comparison",
        color_discrete_sequence=[
            "#E10600",
            "#3671C6"
        ]
    )

    fig.update_layout(
        height=420,
        yaxis_title="Error (seconds)",
        xaxis_title="Machine Learning Model",
        legend_title="Evaluation Metric"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # Best performing model

    best_model = comparison.iloc[0]

    st.success(
        f"Lowest test MAE: "
        f"{best_model['Model']} | "
        f"{best_model['MAE']:.3f} seconds"
    )

    st.caption(
        "Results represent historical within-race "
        "evaluation, not validated future-race "
        "forecasting."
    )


    # PHASE 9.4 - EXPLAINABLE AI

    st.divider()

    st.header("🔍 Explainable AI")

    st.caption(
        "Understanding Random Forest predictions"
    )

    importance = get_feature_importance(output)

    if not importance.empty:

        st.subheader("Feature Importance")

        fig_importance = px.bar(
            importance,
            x="Importance",
            y="Feature",
            orientation="h",
            text="Importance",
            template="plotly_dark",
            color_discrete_sequence=["#E10600"]
        )

        fig_importance.update_traces(
            texttemplate="%{text:.2f}%",
            textposition="outside",
            cliponaxis=False
        )

        fig_importance.update_layout(
            height=350,
            xaxis_title="Feature Importance (%)",
            yaxis_title="Input Features",
            xaxis_range=[0, 115],
            yaxis=dict(autorange="reversed"),
            showlegend=False
        )

        st.plotly_chart(
            fig_importance,
            use_container_width=True
        )

        st.dataframe(
            importance.round(2),
            hide_index=True,
            use_container_width=True
        )

        # Automated model explanation

        st.subheader("Automated Model Explanation")

        top_feature = importance.iloc[0]

        if importance["Importance"].sum() > 0:

            st.info(
                f"{top_feature['Feature']} has "
                f"the highest feature importance "
                f"at {top_feature['Importance']:.2f}%."
            )

        else:

            st.info(
                "The model did not identify "
                "meaningful feature importance."
            )

        st.caption(
            "Feature importance describes how the "
            "Random Forest uses input variables. "
            "It does not establish causation."
        )

    else:

        st.warning(
            "Feature importance is unavailable."
        )


    # PHASE 9.5 - PREDICTION VISUALIZATION

    st.divider()

    st.header("📈 Actual vs Predicted Lap Times")

    st.caption(
        f"Selected model: {selected_model}"
    )

    prediction_data = get_prediction_data(
        output,
        selected_model
    )

    if prediction_data.empty:

        st.warning("Prediction data unavailable.")

        return

    # Driver selection

    driver_numbers = sorted(
        prediction_data["driver_number"]
        .unique()
        .tolist()
    )

    selected_driver = st.selectbox(
        "Select Driver for Prediction Analysis",
        driver_numbers,
        format_func=lambda x: f"Driver {x}",
        key="ml_prediction_driver"
    )

    driver_data = prediction_data[
        prediction_data["driver_number"]
        == selected_driver
    ].sort_values("lap_number")

    # Actual vs predicted line chart

    fig_prediction = go.Figure()

    fig_prediction.add_trace(
        go.Scatter(
            x=driver_data["lap_number"],
            y=driver_data["Actual"],
            mode="lines+markers",
            name="Actual Lap Time",
            line=dict(
                color="#3671C6",
                width=3
            )
        )
    )

    fig_prediction.add_trace(
        go.Scatter(
            x=driver_data["lap_number"],
            y=driver_data["Predicted"],
            mode="lines+markers",
            name="Predicted Lap Time",
            line=dict(
                color="#E10600",
                width=3,
                dash="dash"
            )
        )
    )

    fig_prediction.update_layout(
        template="plotly_dark",
        title="Actual vs Predicted Lap Times",
        xaxis_title="Lap Number",
        yaxis_title="Lap Time (seconds)",
        hovermode="x unified",
        height=450
    )

    st.plotly_chart(
        fig_prediction,
        use_container_width=True
    )

    # Driver-specific evaluation

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Average Actual Time",
        f"{driver_data['Actual'].mean():.3f} s"
    )

    col2.metric(
        "Average Predicted Time",
        f"{driver_data['Predicted'].mean():.3f} s"
    )

    col3.metric(
        "Driver Test MAE",
        f"{driver_data['Absolute_Error'].mean():.3f} s"
    )


    # Prediction accuracy scatter plot

    st.subheader("Prediction Accuracy Analysis")

    fig_scatter = px.scatter(
        prediction_data,
        x="Actual",
        y="Predicted",
        hover_data=[
            "driver_number",
            "lap_number",
            "Absolute_Error"
        ],
        template="plotly_dark",
        color_discrete_sequence=["#E10600"],
        title="Actual vs Predicted - All Test Records"
    )

    min_value = min(
        prediction_data["Actual"].min(),
        prediction_data["Predicted"].min()
    )

    max_value = max(
        prediction_data["Actual"].max(),
        prediction_data["Predicted"].max()
    )

    # Perfect prediction reference line

    fig_scatter.add_trace(
        go.Scatter(
            x=[min_value, max_value],
            y=[min_value, max_value],
            mode="lines",
            name="Perfect Prediction",
            line=dict(
                color="white",
                dash="dash",
                width=2
            )
        )
    )

    fig_scatter.update_layout(
        height=500,
        xaxis_title="Actual Lap Time (seconds)",
        yaxis_title="Predicted Lap Time (seconds)"
    )

    fig_scatter.update_yaxes(
        scaleanchor="x",
        scaleratio=1
    )

    st.plotly_chart(
        fig_scatter,
        use_container_width=True
    )

    st.caption(
        "Points closer to the diagonal line "
        "represent more accurate predictions."
    )


    # Download prediction results

    st.subheader("Prediction Dataset")

    display_columns = [
        "driver_number",
        "lap_number",
        "Actual",
        "Predicted",
        "Residual",
        "Absolute_Error"
    ]

    export_data = prediction_data[
        display_columns
    ]

    st.dataframe(
        export_data.round(3),
        hide_index=True,
        use_container_width=True
    )

    csv = export_data.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="📥 Download Prediction Results",
        data=csv,
        file_name="f1_ml_predictions.csv",
        mime="text/csv",
        key="download_ml_predictions"
    )


    # PHASE 9.6 - RESIDUAL ERROR ANALYSIS

    st.divider()

    st.header("📊 Residual Error Analysis")

    st.caption(
        f"Error analysis for {selected_model}"
    )

    residual_stats = calculate_residual_statistics(
        prediction_data
    )

    if residual_stats is None:

        st.warning("Residual data unavailable.")

        return

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Mean Residual",
        f"{residual_stats['mean_residual']:+.3f} s"
    )

    col2.metric(
        "Error Std. Dev.",
        f"{residual_stats['std_residual']:.3f} s"
    )

    col3.metric(
        "Maximum Error",
        f"{residual_stats['maximum_error']:.3f} s"
    )

    col4.metric(
        "Within 1 Second",
        f"{residual_stats['within_one_second']:.1f}%"
    )


    st.subheader("Residual Distribution")

    fig_histogram = px.histogram(
        prediction_data,
        x="Residual",
        nbins=40,
        template="plotly_dark",
        color_discrete_sequence=["#E10600"],
        title="Distribution of Prediction Errors"
    )

    fig_histogram.add_vline(
        x=0,
        line_dash="dash",
        line_color="white",
        annotation_text="Zero Error"
    )

    fig_histogram.update_layout(
        height=400,
        xaxis_title="Residual (seconds)",
        yaxis_title="Frequency",
        bargap=0.05
    )

    st.plotly_chart(
        fig_histogram,
        use_container_width=True
    )

    st.caption(
        "A distribution centered near zero "
        "suggests low average prediction bias."
    )


    st.subheader("Residual Scatter Analysis")

    fig_residual = px.scatter(
        prediction_data,
        x="Predicted",
        y="Residual",
        hover_data=[
            "driver_number",
            "lap_number",
            "Actual"
        ],
        template="plotly_dark",
        color_discrete_sequence=["#3671C6"],
        title="Residuals vs Predicted Lap Times"
    )

    fig_residual.add_hline(
        y=0,
        line_dash="dash",
        line_color="white"
    )

    fig_residual.update_layout(
        height=450,
        xaxis_title="Predicted Lap Time (seconds)",
        yaxis_title="Residual (seconds)"
    )

    st.plotly_chart(
        fig_residual,
        use_container_width=True
    )

    st.caption(
        "Visible patterns may indicate systematic "
        "errors or missing explanatory features."
    )


    st.subheader("Prediction Error Thresholds")

    thresholds = pd.DataFrame({
        "Error Threshold": [
            "Within 0.5 seconds",
            "Within 1 second",
            "Within 2 seconds"
        ],

        "Percentage": [
            residual_stats["within_half_second"],
            residual_stats["within_one_second"],
            residual_stats["within_two_seconds"]
        ]
    })

    fig_threshold = px.bar(
        thresholds,
        x="Percentage",
        y="Error Threshold",
        orientation="h",
        text="Percentage",
        template="plotly_dark",
        color_discrete_sequence=["#16a34a"]
    )

    fig_threshold.update_traces(
        texttemplate="%{text:.1f}%",
        textposition="outside",
        cliponaxis=False
    )

    fig_threshold.update_layout(
        height=300,
        xaxis_range=[0, 115],
        xaxis_title="Percentage of Test Predictions",
        yaxis_title="",
        yaxis=dict(autorange="reversed")
    )

    st.plotly_chart(
        fig_threshold,
        use_container_width=True
    )


    st.subheader("🤖 Automated Model Evaluation")

    bias = residual_stats["mean_residual"]

    mae = residual_stats["mean_absolute_error"]

    coverage = residual_stats["within_one_second"]

    # Evaluate average prediction bias

    if abs(bias) <= 0.1:

        st.info(
            "The model has low average prediction "
            "bias under the selected threshold."
        )

    elif bias > 0:

        st.warning(
            f"The model underestimates historical "
            f"lap durations by {bias:.3f} seconds "
            f"on average."
        )

    else:

        st.warning(
            f"The model overestimates historical "
            f"lap durations by {abs(bias):.3f} "
            f"seconds on average."
        )

    # Prediction error summary

    st.info(
        f"The average absolute prediction error "
        f"is {mae:.3f} seconds. "
        f"{coverage:.1f}% of test predictions "
        f"are within one second of actual values."
    )

    # Compare against the simple baseline

    baseline_mae = results[
        "Previous Lap Baseline"
    ]["MAE"]

    if selected_model == "Previous Lap Baseline":

        st.info(
            "You are currently viewing the "
            "benchmark model."
        )

    elif baseline_mae > 0:

        improvement = (
            (baseline_mae - mae)
            / baseline_mae
        ) * 100

        if improvement > 0:

            st.success(
                f"{selected_model} reduces MAE "
                f"by {improvement:.2f}% compared "
                f"with the previous-lap baseline."
            )

        elif improvement < 0:

            st.warning(
                f"{selected_model} has "
                f"{abs(improvement):.2f}% higher "
                f"MAE than the baseline."
            )

        else:

            st.info(
                "The model and baseline have "
                "equal MAE."
            )

    st.caption(
        "Evaluation uses held-out historical "
        "records. Results do not guarantee "
        "performance on future races."
    )

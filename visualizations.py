
import plotly.graph_objects as go


def plot_lap_comparison(laps1, laps2, driver1, driver2):

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=laps1["LapNumber"],
        y=laps1["LapTimeSeconds"],
        mode="lines+markers",
        name=driver1,
        line=dict(color="#FF8700", width=2)
    ))

    fig.add_trace(go.Scatter(
        x=laps2["LapNumber"],
        y=laps2["LapTimeSeconds"],
        mode="lines+markers",
        name=driver2,
        line=dict(color="#3671C6", width=2)
    ))

    fig.update_layout(
        title="Driver Lap Time Comparison",
        xaxis_title="Lap Number",
        yaxis_title="Lap Time (seconds)",
        template="plotly_dark",
        hovermode="x unified",
        height=450
    )

    return apply_chart_theme(fig)


def plot_lap_delta(comparison, driver1, driver2):

    colors = [
        "#FF8700" if x < 0 else "#3671C6"
        for x in comparison["Delta"]
    ]

    fig = go.Figure(go.Bar(
        x=comparison["LapNumber"],
        y=comparison["Delta"],
        marker_color=colors
    ))

    fig.add_hline(y=0, line_color="white")

    fig.update_layout(
        title=f"Lap Delta: {driver1} vs {driver2}",
        xaxis_title="Lap Number",
        yaxis_title="Time Difference (seconds)",
        template="plotly_dark",
        height=400
    )

    return apply_chart_theme(fig)


from plotly.subplots import make_subplots


def plot_telemetry(data1, data2, driver1, driver2):

    channels = [
        ("speed", "Speed (km/h)"),
        ("throttle", "Throttle (%)"),
        ("brake", "Brake Status"),
        ("rpm", "Engine RPM"),
        ("n_gear", "Gear")
    ]

    fig = make_subplots(
        rows=5,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.04,
        subplot_titles=[
            title for _, title in channels
        ]
    )

    for row, (column, title) in enumerate(
        channels, start=1
    ):

        for data, name, color in [
            (data1, driver1, "#FF8700"),
            (data2, driver2, "#3671C6")
        ]:

            if column not in data.columns:
                continue

            fig.add_trace(
                go.Scatter(
                    x=data["ElapsedTime"],
                    y=data[column],
                    mode="lines",
                    name=name,
                    legendgroup=name,
                    showlegend=(row == 1),
                    line=dict(
                        color=color,
                        width=1.5
                    )
                ),
                row=row,
                col=1
            )

    fig.update_xaxes(
        title_text="Elapsed Time (seconds)",
        row=5,
        col=1
    )

    fig.update_layout(
        title="Historical Driver Telemetry",
        template="plotly_dark",
        height=1000,
        hovermode="x unified"
    )

    return apply_chart_theme(fig)


def plot_circuit_heatmap(data, driver_name,
                         speed_min, speed_max):

    fig = go.Figure()

    # Circuit outline
    fig.add_trace(
        go.Scatter(
            x=data["x"],
            y=data["y"],
            mode="lines",
            line=dict(
                color="#555555",
                width=8
            ),
            hoverinfo="skip",
            showlegend=False
        )
    )

    # Historical speed visualization
    fig.add_trace(
        go.Scatter(
            x=data["x"],
            y=data["y"],
            mode="markers",
            marker=dict(
                size=6,
                color=data["speed"],
                colorscale="Turbo",
                cmin=speed_min,
                cmax=speed_max,
                showscale=True,
                colorbar=dict(
                    title="Speed (km/h)"
                )
            ),
            customdata=data["speed"],
            hovertemplate=(
                "Recorded speed: "
                "%{customdata:.0f} km/h"
                "<extra></extra>"
            ),
            showlegend=False
        )
    )

    fig.update_layout(
        title=f"{driver_name} - Circuit Heatmap",
        template="plotly_dark",
        height=550,
        margin=dict(l=10, r=10, t=60, b=10),
        xaxis=dict(
            visible=False,
            showgrid=False
        ),
        yaxis=dict(
            visible=False,
            showgrid=False,
            scaleanchor="x",
            scaleratio=1
        )
    )

    return apply_chart_theme(fig)


def apply_chart_theme(fig):

    fig.update_layout(
        paper_bgcolor="#161B22",
        plot_bgcolor="#161B22",

        font=dict(
            family="Arial",
            color="#F5F5F5",
            size=13
        ),

        title_font=dict(
            size=20,
            color="#FFFFFF"
        ),

        hoverlabel=dict(
            bgcolor="#21262D",
            font_color="#FFFFFF"
        ),

        legend=dict(
            bgcolor="rgba(0,0,0,0)"
        )
    )

    fig.update_xaxes(
        gridcolor="#292E36",
        zerolinecolor="#444444"
    )

    fig.update_yaxes(
        gridcolor="#292E36",
        zerolinecolor="#444444"
    )

    return fig

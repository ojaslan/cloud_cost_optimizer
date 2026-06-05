import json
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from config.settings import MOCK_AWS_RESOURCES

def get_cost_breakdown_chart() -> go.Figure:
    """Donut chart – current monthly cost by service."""
    ec2_cost = sum(i["monthly_cost"] for i in MOCK_AWS_RESOURCES["ec2_instances"])
    s3_cost  = sum(b["monthly_cost"] for b in MOCK_AWS_RESOURCES["s3_buckets"])
    rds_cost = sum(d["monthly_cost"] for d in MOCK_AWS_RESOURCES["rds_instances"])

    fig = go.Figure(data=[go.Pie(
        labels=["EC2", "S3", "RDS"],
        values=[ec2_cost, s3_cost, rds_cost],
        hole=0.55,
        marker=dict(colors=["#FF6B35", "#4ECDC4", "#45B7D1"]),
        textinfo="label+percent",
        textfont_size=13,
    )])
    fig.update_layout(
        title=dict(text="💰 Monthly Cost Breakdown by Service", font_size=16),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(orientation="h", yanchor="bottom", y=-0.2),
        margin=dict(t=50, b=20, l=20, r=20),
        height=350,
    )
    return fig
 
 
def get_savings_opportunity_chart() -> go.Figure:
    """Grouped bar chart – current cost vs. optimised cost per service."""
    services   = ["EC2", "S3", "RDS"]
    current    = [
        sum(i["monthly_cost"] for i in MOCK_AWS_RESOURCES["ec2_instances"]),
        sum(b["monthly_cost"] for b in MOCK_AWS_RESOURCES["s3_buckets"]),
        sum(d["monthly_cost"] for d in MOCK_AWS_RESOURCES["rds_instances"]),
    ]
    # Rough savings percentages from tool logic
    optimised  = [round(c * 0.52, 2) for c in current]
 
    fig = go.Figure(data=[
        go.Bar(name="Current Cost",   x=services, y=current,   marker_color="#FF6B35"),
        go.Bar(name="Optimised Cost", x=services, y=optimised, marker_color="#4ECDC4"),
    ])
    fig.update_layout(
        barmode="group",
        title=dict(text="📊 Savings Opportunity by Service", font_size=16),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        yaxis=dict(title="USD / Month", gridcolor="#2a2a3e"),
        xaxis=dict(gridcolor="#2a2a3e"),
        legend=dict(orientation="h", yanchor="bottom", y=-0.25),
        margin=dict(t=50, b=20, l=20, r=20),
        height=350,
        font=dict(color="#e0e0e0"),
    )
    return fig
 
 
def get_ec2_cpu_chart() -> go.Figure:
    """Horizontal bar chart showing EC2 CPU utilisation."""
    instances = MOCK_AWS_RESOURCES["ec2_instances"]
    ids  = [i["id"] for i in instances]
    cpus = [i["cpu_avg"] for i in instances]
    colors = ["#FF4444" if c < 5 else "#FFA500" if c < 20 else "#4ECDC4" for c in cpus]
 
    fig = go.Figure(go.Bar(
        x=cpus, y=ids,
        orientation="h",
        marker_color=colors,
        text=[f"{c}%" for c in cpus],
        textposition="outside",
    ))
    fig.add_vline(x=20, line_dash="dash", line_color="#888", annotation_text="20% threshold")
    fig.update_layout(
        title=dict(text="🖥️ EC2 CPU Utilisation (%)", font_size=16),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(title="Avg CPU %", range=[0, 30], gridcolor="#2a2a3e"),
        yaxis=dict(gridcolor="#2a2a3e"),
        margin=dict(t=50, b=20, l=20, r=80),
        height=320,
        font=dict(color="#e0e0e0"),
    )
    return fig
 
 
def get_s3_access_chart() -> go.Figure:
    """Scatter plot – S3 bucket size vs. days since last access."""
    buckets = MOCK_AWS_RESOURCES["s3_buckets"]
    df = pd.DataFrame(buckets)
 
    fig = px.scatter(
        df, x="last_accessed_days", y="size_gb",
        size="monthly_cost", color="monthly_cost",
        text="name",
        color_continuous_scale="RdYlGn_r",
        labels={"last_accessed_days": "Days Since Last Access", "size_gb": "Size (GB)"},
        title="🗄️ S3 Buckets – Size vs. Last Accessed",
    )
    fig.update_traces(textposition="top center", textfont_size=10)
    fig.add_vline(x=90, line_dash="dash", line_color="#FFA500", annotation_text="90-day threshold")
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e0e0e0"),
        height=340,
        margin=dict(t=50, b=20, l=20, r=20),
    )
    return fig
 
 
def format_currency(amount: float) -> str:
    return f"${amount:,.2f}"
 
 
def parse_agent_steps(intermediate_steps: list) -> list:
    """Convert LangChain intermediate steps into a friendly display format."""
    parsed = []
    for action, observation in intermediate_steps:
        parsed.append({
            "tool":       action.tool,
            "input":      action.tool_input,
            "output":     observation[:800] + ("…" if len(observation) > 800 else ""),
        })
    return parsed
 
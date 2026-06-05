import json
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
 
from langchain.tools import tool
from config.settings import MOCK_AWS_RESOURCES
 
 
# ─────────────────────────────────────────────
# Tool 1 – EC2 Instance Analyser
# ─────────────────────────────────────────────
@tool
def analyze_ec2_instances(query: str = "") -> str:
    """
    Analyse all EC2 instances for underutilisation, idle resources, and
    rightsizing opportunities. Returns a JSON summary with recommendations.
    """
    instances = MOCK_AWS_RESOURCES["ec2_instances"]
    results = []
 
    for inst in instances:
        rec = {
            "instance_id":   inst["id"],
            "type":          inst["type"],
            "state":         inst["state"],
            "avg_cpu_%":     inst["cpu_avg"],
            "monthly_cost":  inst["monthly_cost"],
            "region":        inst["region"],
            "issues":        [],
            "recommendations": [],
            "estimated_savings": 0.0,
        }
 
        # Stopped instance – just paying for EBS
        if inst["state"] == "stopped":
            rec["issues"].append("Instance is STOPPED but still incurring EBS charges.")
            rec["recommendations"].append("Terminate if unused or create an AMI snapshot and terminate.")
            rec["estimated_savings"] = inst["monthly_cost"]
 
        # Very low CPU → downsize
        elif inst["cpu_avg"] < 5:
            rec["issues"].append(f"Critically low CPU utilisation ({inst['cpu_avg']}% avg).")
            rec["recommendations"].append("Rightsize to a smaller instance type (1–2 sizes down).")
            rec["estimated_savings"] = round(inst["monthly_cost"] * 0.55, 2)
 
        # Low CPU → consider Reserved Instance
        elif inst["cpu_avg"] < 20:
            rec["issues"].append(f"Low CPU utilisation ({inst['cpu_avg']}% avg) for an on-demand instance.")
            rec["recommendations"].append("Purchase a 1-year Reserved Instance for ~40% savings.")
            rec["estimated_savings"] = round(inst["monthly_cost"] * 0.40, 2)
 
        results.append(rec)
 
    total_savings = sum(r["estimated_savings"] for r in results)
    return json.dumps({
        "service": "EC2",
        "total_instances": len(results),
        "total_monthly_cost": sum(i["monthly_cost"] for i in instances),
        "estimated_monthly_savings": round(total_savings, 2),
        "instances": results,
    }, indent=2)
 
 
# ─────────────────────────────────────────────
# Tool 2 – S3 Storage Optimiser
# ─────────────────────────────────────────────
@tool
def optimize_s3_storage(query: str = "") -> str:
    """
    Identify S3 buckets with high costs, infrequent access, or no lifecycle
    policies. Returns recommendations for storage class transitions and cleanup.
    """
    buckets = MOCK_AWS_RESOURCES["s3_buckets"]
    results = []
 
    for b in buckets:
        rec = {
            "bucket": b["name"],
            "size_gb": b["size_gb"],
            "monthly_cost_usd": b["monthly_cost"],
            "last_accessed_days_ago": b["last_accessed_days"],
            "issues": [],
            "recommendations": [],
            "estimated_savings": 0.0,
        }
 
        # Very stale data
        if b["last_accessed_days"] > 365:
            rec["issues"].append("Not accessed in over a year – likely abandoned.")
            rec["recommendations"].append("Archive to S3 Glacier Deep Archive (cost ≈ $0.00099/GB/month).")
            new_cost = round(b["size_gb"] * 0.00099, 2)
            rec["estimated_savings"] = round(b["monthly_cost"] - new_cost, 2)
 
        elif b["last_accessed_days"] > 90:
            rec["issues"].append(f"Infrequently accessed ({b['last_accessed_days']} days).")
            rec["recommendations"].append("Transition to S3 Infrequent Access tier (~45% cheaper).")
            rec["estimated_savings"] = round(b["monthly_cost"] * 0.45, 2)
 
        elif b["last_accessed_days"] > 30:
            rec["issues"].append("Accessed less than once a month.")
            rec["recommendations"].append("Add a lifecycle policy to auto-transition after 30 days.")
            rec["estimated_savings"] = round(b["monthly_cost"] * 0.20, 2)
 
        results.append(rec)
 
    total_savings = sum(r["estimated_savings"] for r in results)
    return json.dumps({
        "service": "S3",
        "total_buckets": len(results),
        "total_monthly_cost": sum(b["monthly_cost"] for b in buckets),
        "estimated_monthly_savings": round(total_savings, 2),
        "buckets": results,
    }, indent=2)
 
 
# ─────────────────────────────────────────────
# Tool 3 – RDS Database Optimiser
# ─────────────────────────────────────────────
@tool
def optimize_rds_databases(query: str = "") -> str:
    """
    Review RDS instances for over-provisioning, unnecessary Multi-AZ in
    non-production, and rightsizing opportunities.
    """
    dbs = MOCK_AWS_RESOURCES["rds_instances"]
    results = []
 
    for db in dbs:
        rec = {
            "db_id": db["id"],
            "instance_type": db["type"],
            "avg_cpu_%": db["cpu_avg"],
            "storage_gb": db["storage_gb"],
            "multi_az": db["multi_az"],
            "monthly_cost_usd": db["monthly_cost"],
            "issues": [],
            "recommendations": [],
            "estimated_savings": 0.0,
        }
 
        # Dev / staging with Multi-AZ is wasteful
        if ("dev" in db["id"] or "staging" in db["id"]) and db["multi_az"]:
            rec["issues"].append("Non-production DB has Multi-AZ enabled unnecessarily.")
            rec["recommendations"].append("Disable Multi-AZ for dev/staging (saves ~50% on instance cost).")
            rec["estimated_savings"] += round(db["monthly_cost"] * 0.50, 2)
 
        # Low CPU
        if db["cpu_avg"] < 5:
            rec["issues"].append(f"Very low CPU utilisation ({db['cpu_avg']}%).")
            rec["recommendations"].append("Downsize to a smaller instance class.")
            rec["estimated_savings"] += round(db["monthly_cost"] * 0.40, 2)
 
        results.append(rec)
 
    total_savings = sum(r["estimated_savings"] for r in results)
    return json.dumps({
        "service": "RDS",
        "total_databases": len(results),
        "total_monthly_cost": sum(db["monthly_cost"] for db in dbs),
        "estimated_monthly_savings": round(total_savings, 2),
        "databases": results,
    }, indent=2)
 
 
# ─────────────────────────────────────────────
# Tool 4 – Full Cost Report Generator
# ─────────────────────────────────────────────
@tool
def generate_cost_report(query: str = "") -> str:
    """
    Generate a comprehensive cloud cost report across all services including
    total spend, breakdown by service, and top saving opportunities.
    """
    ec2_data = json.loads(analyze_ec2_instances.invoke(""))
    s3_data  = json.loads(optimize_s3_storage.invoke(""))
    rds_data = json.loads(optimize_rds_databases.invoke(""))
 
    total_bill     = MOCK_AWS_RESOURCES["total_monthly_bill"]
    total_savings  = (
        ec2_data["estimated_monthly_savings"] +
        s3_data["estimated_monthly_savings"] +
        rds_data["estimated_monthly_savings"]
    )
 
    report = {
        "cloud_provider": "AWS",
        "report_period": "Current Month",
        "total_monthly_bill_usd": total_bill,
        "total_estimated_savings_usd": round(total_savings, 2),
        "savings_percentage": round((total_savings / total_bill) * 100, 1),
        "breakdown_by_service": {
            "EC2": {
                "monthly_cost": ec2_data["total_monthly_cost"],
                "savings_opportunity": ec2_data["estimated_monthly_savings"],
            },
            "S3": {
                "monthly_cost": s3_data["total_monthly_cost"],
                "savings_opportunity": s3_data["estimated_monthly_savings"],
            },
            "RDS": {
                "monthly_cost": rds_data["total_monthly_cost"],
                "savings_opportunity": rds_data["estimated_monthly_savings"],
            },
        },
        "top_recommendations": [
            "Terminate or rightsize idle/underutilised EC2 instances.",
            "Archive S3 data older than 90 days to IA or Glacier tiers.",
            "Disable Multi-AZ on dev/staging RDS instances.",
            "Purchase Reserved Instances for steady-state workloads.",
            "Implement resource tagging for better cost attribution.",
        ],
    }
    return json.dumps(report, indent=2)
 
 
# ─────────────────────────────────────────────
# Tool 5 – Reserved Instance Advisor
# ─────────────────────────────────────────────
@tool
def reserved_instance_advisor(query: str = "") -> str:
    """
    Analyse current on-demand usage and recommend Reserved Instance (RI)
    or Savings Plan purchases that maximise long-term savings.
    """
    instances = MOCK_AWS_RESOURCES["ec2_instances"]
    running   = [i for i in instances if i["state"] == "running"]
 
    recommendations = []
    total_on_demand_monthly = sum(i["monthly_cost"] for i in running)
 
    for inst in running:
        if inst["cpu_avg"] > 5:  # Consistently used
            one_yr_savings  = round(inst["monthly_cost"] * 0.40 * 12, 2)
            three_yr_savings = round(inst["monthly_cost"] * 0.60 * 12, 2)
            recommendations.append({
                "instance_id":          inst["id"],
                "instance_type":        inst["type"],
                "current_monthly_cost": inst["monthly_cost"],
                "1yr_RI_annual_savings": one_yr_savings,
                "3yr_RI_annual_savings": three_yr_savings,
                "recommendation":       f"Purchase 1-year RI for {inst['type']} in {inst['region']}.",
            })
 
    return json.dumps({
        "service": "Reserved Instances",
        "total_on_demand_monthly_cost": round(total_on_demand_monthly, 2),
        "total_1yr_annual_savings":     round(sum(r["1yr_RI_annual_savings"] for r in recommendations), 2),
        "total_3yr_annual_savings":     round(sum(r["3yr_RI_annual_savings"] for r in recommendations), 2),
        "recommendations":             recommendations,
    }, indent=2)
 
 
# Export all tools for the agent
ALL_TOOLS = [
    analyze_ec2_instances,
    optimize_s3_storage,
    optimize_rds_databases,
    generate_cost_report,
    reserved_instance_advisor,
]
 
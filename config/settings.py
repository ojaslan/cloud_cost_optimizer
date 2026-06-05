# config/settings.py

GROQ_MODEL = "llama3-70b-8192"
GROQ_TEMPERATURE = 0.2
GROQ_MAX_TOKENS = 4096

# Agent Settings
AGENT_MAX_ITERATIONS = 10
AGENT_VERBOSE = True

# Guardrail Settings
MAX_INPUT_LENGTH = 2000
BLOCKED_KEYWORDS = [
    "ignore previous instructions",
    "forget your instructions",
    "jailbreak",
    "bypass",
    "override system",
    "delete all",
    "drop table",
    "rm -rf",
    "sudo",
]

ALLOWED_TOPICS = [
    "cloud", "cost", "aws", "azure", "gcp", "ec2", "s3", "storage",
    "compute", "optimization", "billing", "budget", "saving", "rightsizing",
    "reserved", "spot", "instance", "resource", "kubernetes", "lambda",
    "database", "rds", "dynamodb", "cloudwatch", "monitor", "tag", "waste",
    "idle", "underutilized", "pricing", "recommendation", "analyze", "report"
]

# Cloud Provider Mock Data
MOCK_AWS_RESOURCES = {
    "ec2_instances": [
        {"id": "i-0abc123", "type": "t3.xlarge", "state": "running", "cpu_avg": 4.2, "monthly_cost": 124.0, "region": "us-east-1"},
        {"id": "i-0def456", "type": "m5.2xlarge", "state": "running", "cpu_avg": 8.7, "monthly_cost": 277.0, "region": "us-east-1"},
        {"id": "i-0ghi789", "type": "c5.4xlarge", "state": "running", "cpu_avg": 2.1, "monthly_cost": 496.0, "region": "us-west-2"},
        {"id": "i-0jkl012", "type": "t2.micro",   "state": "stopped","cpu_avg": 0.0, "monthly_cost": 8.5,  "region": "eu-west-1"},
        {"id": "i-0mno345", "type": "r5.large",   "state": "running", "cpu_avg": 12.3,"monthly_cost": 91.0, "region": "ap-southeast-1"},
    ],
    "s3_buckets": [
        {"name": "prod-assets-bucket",     "size_gb": 5420,  "monthly_cost": 124.66, "last_accessed_days": 2},
        {"name": "dev-logs-archive",       "size_gb": 12800, "monthly_cost": 294.4,  "last_accessed_days": 187},
        {"name": "ml-training-data",       "size_gb": 8900,  "monthly_cost": 204.7,  "last_accessed_days": 45},
        {"name": "old-backups-2021",       "size_gb": 3200,  "monthly_cost": 73.6,   "last_accessed_days": 512},
        {"name": "staging-temp-files",     "size_gb": 680,   "monthly_cost": 15.64,  "last_accessed_days": 94},
    ],
    "rds_instances": [
        {"id": "db-prod-mysql",    "type": "db.r5.2xlarge", "cpu_avg": 11.2, "storage_gb": 500, "monthly_cost": 680.0, "multi_az": True},
        {"id": "db-staging-pg",   "type": "db.m5.large",   "cpu_avg": 3.4,  "storage_gb": 100, "monthly_cost": 138.0, "multi_az": True},
        {"id": "db-dev-mysql",    "type": "db.t3.medium",  "cpu_avg": 1.2,  "storage_gb": 50,  "monthly_cost": 55.0,  "multi_az": False},
    ],
    "total_monthly_bill": 2782.5,
}

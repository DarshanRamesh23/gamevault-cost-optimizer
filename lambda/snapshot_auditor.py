import boto3
import json
import os
from datetime import datetime, timezone, timedelta

REGION = os.environ.get("AWS_REGION", "ap-south-1")
SNS_TOPIC_ARN = os.environ.get("SNS_TOPIC_ARN", "")
SNAPSHOT_AGE_DAYS = int(os.environ.get("SNAPSHOT_AGE_DAYS", "30"))

ec2 = boto3.client("ec2", region_name=REGION)
sns = boto3.client("sns", region_name=REGION)

def get_unused_snapshots():
    snapshots = ec2.describe_snapshots(OwnerIds=["self"])["Snapshots"]
    volumes = ec2.describe_volumes()["Volumes"]
    
    # Exclude deleting/deleted volumes — they're gone
    active_volume_ids = {
        v["VolumeId"] for v in volumes
        if v["State"] not in ["deleting", "deleted"]
    }
    
    unused = []
    cutoff = datetime.now(timezone.utc) - timedelta(days=SNAPSHOT_AGE_DAYS)
    
    for snap in snapshots:
        volume_id = snap.get("VolumeId", "")
        start_time = snap["StartTime"]
        size_gb = snap["VolumeSize"]
        
        if volume_id not in active_volume_ids and start_time < cutoff:
            unused.append({
                "SnapshotId": snap["SnapshotId"],
                "VolumeId": volume_id,
                "AgeDays": (datetime.now(timezone.utc) - start_time).days,
                "SizeGB": size_gb,
                "EstimatedMonthlyCost": round(size_gb * 0.05, 2),
            })
    
    return unused

def send_alert(unused):
    total_gb = sum(r["SizeGB"] for r in unused)
    total_cost = sum(r["EstimatedMonthlyCost"] for r in unused)
    
    lines = [
        "GameVault Cost Optimizer — Unused EBS Snapshots Report",
        f"Scanned: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
        "="*50
    ]
    for r in unused:
        lines.append(f"  {r['SnapshotId']} | {r['SizeGB']} GB | {r['AgeDays']} days old | ~${r['EstimatedMonthlyCost']}/mo")
    lines.append("="*50)
    lines.append(f"Total: {total_gb} GB | Estimated savings: ~${total_cost}/month")
    
    sns.publish(
        TopicArn=SNS_TOPIC_ARN,
        Subject=f"[GameVault] {len(unused)} unused snapshot(s) found — ~${total_cost}/mo waste",
        Message="\n".join(lines)
    )

def lambda_handler(event, context):
    unused = get_unused_snapshots()
    if not unused:
        print("No unused snapshots. Account clean.")
        return {"statusCode": 200, "body": "No unused snapshots found."}
    send_alert(unused)
    print(f"Alert sent. {len(unused)} snapshot(s) flagged.")
    return {
        "statusCode": 200,
        "body": json.dumps({"flagged": len(unused), "snapshots": unused})
    }

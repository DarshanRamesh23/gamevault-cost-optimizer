import boto3
from datetime import datetime, timezone, timedelta

REGION = "ap-south-1"
SNAPSHOT_AGE_DAYS = 30

ec2 = boto3.client("ec2", region_name=REGION)

def get_unused_snapshots():
    snapshots = ec2.describe_snapshots(OwnerIds=["self"])["Snapshots"]
    volumes = ec2.describe_volumes()["Volumes"]
    active_volume_ids = {v["VolumeId"] for v in volumes}
    
    unused = []
    cutoff = datetime.now(timezone.utc) - timedelta(days=SNAPSHOT_AGE_DAYS)
    
    for snap in snapshots:
        snap_id = snap["SnapshotId"]
        volume_id = snap.get("VolumeId", "")
        start_time = snap["StartTime"]
        size_gb = snap["VolumeSize"]
        
        if volume_id not in active_volume_ids and start_time < cutoff:
            unused.append({
                "SnapshotId": snap_id,
                "VolumeId": volume_id,
                "AgeDays": (datetime.now(timezone.utc) - start_time).days,
                "SizeGB": size_gb,
                "EstimatedMonthlyCost": round(size_gb * 0.05, 2),
            })
    
    return unused

if __name__ == "__main__":
    results = get_unused_snapshots()
    
    if not results:
        print("No unused snapshots found. Account clean.")
    else:
        total_gb = sum(r["SizeGB"] for r in results)
        total_cost = sum(r["EstimatedMonthlyCost"] for r in results)
        print(f"Found {len(results)} unused snapshot(s):\n")
        for r in results:
            print(f"  {r['SnapshotId']} | {r['SizeGB']} GB | {r['AgeDays']} days old | ~${r['EstimatedMonthlyCost']}/mo")
        print(f"\nTotal waste: {total_gb} GB | ~${total_cost}/month")

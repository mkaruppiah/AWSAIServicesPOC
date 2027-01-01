import boto3

def check(title, action):
    print("\n" + title)
    try:
        action()
    except Exception as error:
        print(" ", type(error).__name__, str(error)[:150])

def quotas():
    client = boto3.client("service-quotas", region_name="ap-southeast-2")
    for page in client.get_paginator("list_service_quotas").paginate(ServiceCode="sagemaker"):
        for q in page["Quotas"]:
            if q["QuotaName"] in ("ml.m5.large for training job usage",
                                  "ml.m5.large for transform job usage"):
                print(f'  {q["QuotaName"]}: {q["Value"]:.0f}')

def buckets():
    names = [b["Name"] for b in boto3.client("s3").list_buckets()["Buckets"]]
    print(" ", [n for n in names if n.startswith("maya-lab13-")] or "none")

def roles():
    pages = boto3.client("iam").get_paginator("list_roles").paginate()
    names = [r["RoleName"] for p in pages for r in p["Roles"]]
    print(" ", [n for n in names if n.startswith("maya-lab13-")] or "none")

check("Quotas:", quotas)
check("Leftover buckets:", buckets)
check("Leftover roles:", roles)

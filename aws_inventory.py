import boto3

REGION = "ap-southeast-2"

def label(x):
    if isinstance(x, str):
        return x
    for key in ("FunctionName", "DBInstanceIdentifier", "Name", "name", "StackName", "logGroupName",
                "repositoryName", "DomainName", "EndpointName", "NotebookInstanceName", "ModelName",
                "TrainingJobName", "agentRuntimeName", "VolumeId", "NatGatewayId", "PublicIp", "id"):
        if key in x:
            status = x.get("State") or x.get("status") or x.get("Status") \
                     or x.get("NotebookInstanceStatus") or x.get("StackStatus") or x.get("EndpointStatus")
            if isinstance(status, dict):
                status = status.get("Name")
            return f"{x[key]} [{status}]" if status else str(x[key])
    return "(unnamed)"

def show(title, service, operation, key, **args):
    try:
        client = boto3.client(service, region_name=REGION)
        if client.can_paginate(operation):
            items = [i for page in client.get_paginator(operation).paginate(**args) for i in page[key]]
        else:
            items = getattr(client, operation)(**args)[key]
        if key == "Reservations":
            items = [f'{i["InstanceId"]} [{i["State"]["Name"]}]' for r in items for i in r["Instances"]]
        print(f"{title}: {len(items)}")
        for item in items:
            print("   ", label(item))
    except Exception as error:
        print(f"{title}: could not check ({type(error).__name__})")

show("EC2 instances", "ec2", "describe_instances", "Reservations")
show("EBS disks", "ec2", "describe_volumes", "Volumes")
show("Elastic IPs", "ec2", "describe_addresses", "Addresses")
show("NAT gateways", "ec2", "describe_nat_gateways", "NatGateways")
show("Lambda functions", "lambda", "list_functions", "Functions")
show("RDS databases", "rds", "describe_db_instances", "DBInstances")
show("DynamoDB tables", "dynamodb", "list_tables", "TableNames")
show("ECS clusters", "ecs", "list_clusters", "clusterArns")
show("ECR repositories", "ecr", "describe_repositories", "repositories")
show("OpenSearch domains", "opensearch", "list_domain_names", "DomainNames")
show("SageMaker endpoints", "sagemaker", "list_endpoints", "Endpoints")
show("SageMaker notebooks", "sagemaker", "list_notebook_instances", "NotebookInstances")
show("SageMaker models", "sagemaker", "list_models", "Models")
show("Training jobs running", "sagemaker", "list_training_jobs", "TrainingJobSummaries", StatusEquals="InProgress")
show("Bedrock guardrails", "bedrock", "list_guardrails", "guardrails")
show("AgentCore runtimes", "bedrock-agentcore-control", "list_agent_runtimes", "agentRuntimes")
show("AgentCore memories", "bedrock-agentcore-control", "list_memories", "memories")
show("CloudFormation stacks", "cloudformation", "describe_stacks", "Stacks")
show("Log groups", "logs", "describe_log_groups", "logGroups")
show("S3 buckets (all regions)", "s3", "list_buckets", "Buckets")

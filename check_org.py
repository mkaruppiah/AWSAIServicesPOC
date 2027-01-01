import boto3

try:
    org = boto3.client("organizations").describe_organization()["Organization"]
    me = boto3.client("sts").get_caller_identity()["Account"]
    name, domain = org["MasterAccountEmail"].split("@")
    print("Management account ends:", org["MasterAccountId"][-4:])
    print("Your account ends:      ", me[-4:])
    print("Owner email:            ", name[:2] + "***@" + domain)
except Exception as error:
    print("Could not read it:", type(error).__name__, str(error)[:120])

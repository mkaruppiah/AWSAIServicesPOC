import boto3

client = boto3.client("comprehend", region_name="ap-southeast-2")

ticket = ("User John Smith (john.smith@example.com, phone 555-0142) reported a login "
          "from IP 203.0.113.25. He had pasted access key AKIAIOSFODNN7EXAMPLE into chat.")

found = client.detect_pii_entities(Text=ticket, LanguageCode="en")["Entities"]

redacted = ticket
for item in sorted(found, key=lambda e: e["BeginOffset"], reverse=True):
    value = ticket[item["BeginOffset"]:item["EndOffset"]]
    print(f'{item["Type"]:20} {item["Score"]:.2f}  {value}')
    redacted = redacted[:item["BeginOffset"]] + "[" + item["Type"] + "]" + redacted[item["EndOffset"]:]

print("\nREDACTED:", redacted)

import json
import math
from pathlib import Path
import boto3

client = boto3.client("bedrock-runtime", region_name="ap-southeast-2")

folder = Path("playbooks")
folder.mkdir(exist_ok=True)
samples = {
    "brute_force.md": "Repeated failed logins: lock the account, block the source IP, check for a later successful login, require MFA, reset the password.",
    "public_s3.md": "Publicly readable S3 bucket: turn on Block Public Access, review access logs, check what data was exposed, notify the data owner.",
    "leaked_key.md": "Leaked AWS access key: deactivate the key, review CloudTrail for its use, remove unknown resources, issue a new key only if needed.",
}
for name, text in samples.items():
    if not (folder / name).exists():
        (folder / name).write_text(text, encoding="utf-8")

def embed(text):
    r = client.invoke_model(modelId="amazon.titan-embed-text-v2:0",
                            body=json.dumps({"inputText": text}))
    return json.loads(r["body"].read())["embedding"]

def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))

docs = {p.name: p.read_text(encoding="utf-8") for p in folder.glob("*.md")}
vectors = {name: embed(text) for name, text in docs.items()}

questions = [
    "Someone keeps guessing the admin password. What do I do?",
    "Our storage is open to the internet. What are the steps?",
    "How do I handle a phishing email?",
]

for question in questions:
    q = embed(question)
    ranked = sorted(docs, key=lambda n: cosine(q, vectors[n]), reverse=True)
    best = ranked[0]
    r = client.converse(
        modelId="amazon.nova-micro-v1:0",
        system=[{"text": "You answer security questions using the playbook provided. The question may describe the same situation in different words, for example guessing a password means repeated failed logins. If the playbook fits the situation, list its steps and add nothing else. If it is about a different kind of incident, reply exactly: Not in the playbooks."}],
        messages=[{"role": "user", "content": [{"text": f"<playbook>{docs[best]}</playbook>\nQuestion: {question}"}]}],
        inferenceConfig={"temperature": 0.0, "maxTokens": 300},
    )
    print(f"\nQ: {question}")
    print("Scores:", ", ".join(f"{n} {cosine(q, vectors[n]):.2f}" for n in ranked))
    print("Source:", best, "| stop:", r["stopReason"])
    print(r["output"]["message"]["content"][0]["text"])

"""Replace usernames with aliases before records reach a model."""


def pseudonymise(records):
    names = {}
    out = []
    for record in records:
        record = dict(record)
        user = record["username"]
        if user != "[REJECTED]":
            record["username"] = names.setdefault(user.lower(), f"user_{len(names) + 1}")
        out.append(record)
    return out, {alias: real for real, alias in names.items()}

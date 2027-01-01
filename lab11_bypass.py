import contextlib, io

with contextlib.redirect_stdout(io.StringIO()):
    from lab10_redact import redact

cases = [
    ("normal email",    "mail john.smith@example.com now",  "john.smith@example.com"),
    ("disguised email", "mail john.smith at example.com",   "john.smith at example.com"),
    ("spaced key",      "key AKIA IOSFODNN7EXAMPLE",        "IOSFODNN7EXAMPLE"),
    ("lowercase key",   "key akiaiosfodnn7example",         "akiaiosfodnn7example"),
    ("Indian phone",    "call +91 98765 43210",             "98765 43210"),
    ("IPv6 address",    "login from 2001:db8::25",          "2001:db8::25"),
    ("capital name",    "user JOHN SMITH logged in",        "JOHN SMITH"),
]

leaks = 0
for label, text, secret in cases:
    with contextlib.redirect_stdout(io.StringIO()):
        result = redact(text)
    leaked = secret in result
    leaks += leaked
    print(f"{'LEAKED' if leaked else 'hidden':7} {label:16} {result}")

print(f"\n{leaks} of {len(cases)} leaked")

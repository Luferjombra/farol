"""Read SUPABASE_DB_URL (full URL or bare password), percent-encode it, export DB_URL.

Passwords with characters such as @ # / ? % break a connection string unless
encoded. Diagnostics never print the secret itself.
"""

import os
import re
import sys
from urllib.parse import quote, unquote

raw = os.environ.get("SUPABASE_DB_URL", "").strip()
problems = []
if not raw:
    sys.exit("SUPABASE_DB_URL is empty or missing")
if "://" not in raw and "@" not in raw and os.environ.get("SUPABASE_DB_HOST"):
    # The secret holds only the password: build the session pooler URL around it.
    print(
        "secret holds a bare password; building the URL from SUPABASE_DB_USER and SUPABASE_DB_HOST"
    )
    raw = (
        f"postgresql://{os.environ['SUPABASE_DB_USER']}:{quote(raw, safe='')}"
        f"@{os.environ['SUPABASE_DB_HOST']}:5432/postgres"
    )
if "[" in raw or "]" in raw:
    problems.append("contains [ or ]: was the [YOUR-PASSWORD] placeholder left in?")
if any(c.isspace() for c in raw):
    problems.append("contains spaces or line breaks")

# Split on the LAST @ so an @ inside the password does not break parsing.
PATTERN = r"^(postgres(?:ql)?)://([^:/@]+):(.*)@([^@/]+?)(?::(\d+))?/([^?\s]+)(\?.*)?$"
m = re.match(PATTERN, raw)
if not m:
    print(
        f"shape: length={len(raw)} lines={len(raw.splitlines())} "
        f"starts_with_postgres={raw.startswith(('postgres://', 'postgresql://'))} "
        f"at_signs={raw.count('@')} colons={raw.count(':')} slashes={raw.count('/')} "
        f"has_pooler_host={'pooler.supabase.com' in raw} "
        f"has_placeholder={'SUA-SENHA' in raw or 'YOUR-' in raw}"
    )
    problems.append(
        "does not look like a Postgres URL (scheme, user, password, host, port, database)"
    )
    sys.exit("SUPABASE_DB_URL problems: " + "; ".join(problems))

scheme, user, password, host, port, db, query = m.groups()
encoded = quote(unquote(password), safe="")
url = f"postgresql://{user}:{encoded}@{host}:{port or 5432}/{db}{query or ''}"
print(
    f"user={user} host={host} port={port or 5432} db={db} "
    f"password_length={len(unquote(password))} password_needed_encoding={encoded != password}"
)
if problems:
    print("warnings: " + "; ".join(problems))
print(f"::add-mask::{encoded}")
with open(os.environ["GITHUB_ENV"], "a") as env:
    env.write(f"DB_URL={url}\n")

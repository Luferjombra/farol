"""Read SUPABASE_DB_URL, percent-encode the password, export DB_URL to the job.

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
if "[" in raw or "]" in raw:
    problems.append("contains [ or ]: was the [YOUR-PASSWORD] placeholder left in?")
if any(c.isspace() for c in raw):
    problems.append("contains spaces or line breaks")

# Split on the LAST @ so an @ inside the password does not break parsing.
m = re.match(r"^(postgres(?:ql)?)://([^:/@]+):(.*)@([^@/]+?)(?::(\d+))?/([^?\s]+)(\?.*)?$", raw)
if not m:
    problems.append("does not look like postgresql://USER:PASSWORD@HOST:PORT/DATABASE")
    sys.exit("SUPABASE_DB_URL problems: " + "; ".join(problems))

scheme, user, password, host, port, db, query = m.groups()
encoded = quote(unquote(password), safe="")
url = f"postgresql://{user}:{encoded}@{host}:{port or 5432}/{db}{query or ''}"
print(f"user={user} host={host} port={port or 5432} db={db} "
      f"password_length={len(unquote(password))} password_needed_encoding={encoded != password}")
if problems:
    print("warnings: " + "; ".join(problems))
print(f"::add-mask::{encoded}")
with open(os.environ["GITHUB_ENV"], "a") as env:
    env.write(f"DB_URL={url}\n")

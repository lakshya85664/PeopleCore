from pathlib import Path
import secrets
p=Path(__file__).resolve().parents[1]/".env"
if p.exists():
    print(".env already exists; preserving it.")
else:
    p.write_text("POSTGRES_PASSWORD="+secrets.token_hex(24)+"\nJWT_SECRET="+secrets.token_hex(32)+"\nSERVICE_KEY="+secrets.token_hex(32)+"\nDEMO_PASSWORD=PeopleCoreDemo!2026\nPEOPLECORE_PORT=8077\n",encoding="utf-8")
    print("Created local synthetic configuration. Do not commit .env.")

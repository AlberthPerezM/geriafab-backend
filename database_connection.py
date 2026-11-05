"""Opciones comunes de PostgreSQL para el backend y el diagnostico."""
import os
import ssl
import tempfile
from functools import lru_cache
from psycopg.conninfo import conninfo_to_dict


@lru_cache(maxsize=1)
def _inline_ca_path(certificate: str) -> str:
    # Validate before creating the file; the connection still verifies the host.
    ssl.create_default_context(cadata=certificate)
    with tempfile.NamedTemporaryFile(mode="w", suffix=".pem", prefix="geriafab-ca-", encoding="utf-8", delete=False) as handle:
        handle.write(certificate)
        return handle.name


def connection_kwargs(database_url: str) -> dict:
    params = conninfo_to_dict(database_url)
    options = {"connect_timeout": 10}
    hosts = params.get("host", "").split(",")
    is_aiven = any(host.lower().endswith(".aivencloud.com") for host in hosts)
    sslmode = os.getenv("DATABASE_SSLMODE", "").strip()
    if sslmode:
        options["sslmode"] = sslmode
    elif is_aiven:
        options["sslmode"] = "verify-full"
    rootcert = os.getenv("DATABASE_SSLROOTCERT", "").strip()
    if rootcert:
        options["sslrootcert"] = rootcert
    elif os.getenv("DATABASE_CA_CERT", "").strip():
        options["sslrootcert"] = _inline_ca_path(os.environ["DATABASE_CA_CERT"])
    return options

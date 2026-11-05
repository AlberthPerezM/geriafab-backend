"""Opciones comunes de PostgreSQL para el backend y el diagnostico."""
import os
from psycopg.conninfo import conninfo_to_dict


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
    return options

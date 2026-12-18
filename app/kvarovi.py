"""Namerno ubačeni kvarovi za demonstraciju teme II-7 (agent koji čita logove).

Kvar se uključuje promenljivom okruženja NSI_KVAR, na primer:

    NSI_KVAR=pad        PATCH nepostojećeg zadatka obara servis (500 umesto 404)
    NSI_KVAR=usporenje  GET /tasks postaje sve sporiji kako lista raste

Bez te promenljive servis radi ispravno, pa testovi iz tests/test_tasks.py
prolaze kao i pre.
"""

import os


def kvar_aktivan(ime: str) -> bool:
    """Da li je uključen kvar sa datim imenom.

    Čita se pri svakom pozivu (a ne jednom pri pokretanju), da bi generator
    logova mogao da menja kvar između scenarija bez ponovnog pokretanja.
    """
    return os.environ.get("NSI_KVAR", "") == ime

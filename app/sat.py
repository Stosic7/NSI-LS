"""Sat servisa: jedino mesto odakle servis čita vreme i gde čeka.

Zašto poseban modul: generator logova (agent/generisi_logove.py) ovde podmeće
lažni sat. Tako se scenario sa usporenjem od nekoliko sekundi napravi za tren,
a vremena u logu i dalje izgledaju kao da je servis zaista čekao.
"""

import time


def sada() -> float:
    """Trenutno vreme u sekundama (Unix vreme)."""
    return time.time()


def spavaj(sekunde: float) -> None:
    """Čeka zadati broj sekundi."""
    time.sleep(sekunde)

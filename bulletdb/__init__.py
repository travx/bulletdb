"""
BulletDB – Ballistic coefficient database for rifle and handgun bullets.

Provides G1 and G7 drag-model BC values compiled from manufacturer
published data for Sierra, Hornady, Berger, Nosler, Lapua, Barnes,
and others.

Quick start::

    from bulletdb import BulletDB

    db = BulletDB()
    results = db.search(caliber="6.5mm", min_bc_g1=0.55)
    for b in results:
        print(b)
"""

from .db import BulletDB
from .models import Bullet

__all__ = ["BulletDB", "Bullet"]
__version__ = "1.0.0"

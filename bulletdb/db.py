"""Core database class for loading and querying bullet BC data."""

import json
import os
from typing import List, Optional

from .models import Bullet


_DATA_PATH = os.path.join(os.path.dirname(__file__), "data", "bullets.json")


class BulletDB:
    """
    In-memory database of bullet ballistic coefficients.

    Load once, query many times::

        db = BulletDB()
        results = db.search(manufacturer="Hornady", caliber="6.5mm")

    Parameters
    ----------
    data_path:
        Path to the JSON data file. Defaults to the bundled ``bullets.json``.
    """

    def __init__(self, data_path: str = _DATA_PATH) -> None:
        with open(data_path, "r", encoding="utf-8") as fh:
            raw = json.load(fh)
        self._bullets: List[Bullet] = [Bullet(**entry) for entry in raw["bullets"]]
        self._meta = {k: v for k, v in raw.items() if k != "bullets"}

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------

    @property
    def bullets(self) -> List[Bullet]:
        """All bullets in the database (read-only list)."""
        return list(self._bullets)

    @property
    def manufacturers(self) -> List[str]:
        """Sorted list of unique manufacturer names."""
        return sorted({b.manufacturer for b in self._bullets})

    @property
    def calibers(self) -> List[str]:
        """Sorted list of unique caliber strings."""
        return sorted({b.caliber for b in self._bullets})

    @property
    def version(self) -> str:
        """Database version string."""
        return self._meta.get("version", "unknown")

    # ------------------------------------------------------------------
    # Query API
    # ------------------------------------------------------------------

    def get(self, bullet_id: int) -> Optional[Bullet]:
        """Return the bullet with the given *id*, or ``None`` if not found."""
        for b in self._bullets:
            if b.id == bullet_id:
                return b
        return None

    def search(
        self,
        *,
        manufacturer: Optional[str] = None,
        caliber: Optional[str] = None,
        min_weight_gr: Optional[float] = None,
        max_weight_gr: Optional[float] = None,
        bullet_type: Optional[str] = None,
        min_bc_g1: Optional[float] = None,
        max_bc_g1: Optional[float] = None,
        min_bc_g7: Optional[float] = None,
        max_bc_g7: Optional[float] = None,
        query: Optional[str] = None,
    ) -> List[Bullet]:
        """
        Filter bullets by one or more criteria.

        All parameters are optional and are combined with AND logic.

        Parameters
        ----------
        manufacturer:
            Exact or case-insensitive partial match on manufacturer name.
        caliber:
            Exact or case-insensitive partial match (e.g. ``"6.5mm"``,
            ``".308"``, ``"308"``, ``"6.5"``).
        min_weight_gr / max_weight_gr:
            Weight range filter in grains.
        bullet_type:
            Case-insensitive partial match on the type code
            (e.g. ``"HPBT"``, ``"ELD"``, ``"VLD"``).
        min_bc_g1 / max_bc_g1:
            G1 BC range filter.
        min_bc_g7 / max_bc_g7:
            G7 BC range filter.
        query:
            Free-text search across manufacturer, name, caliber, and notes.

        Returns
        -------
        List[Bullet]
            Matching bullets sorted by caliber then weight.
        """
        results = self._bullets

        if manufacturer is not None:
            mfg_lower = manufacturer.lower()
            results = [b for b in results if mfg_lower in b.manufacturer.lower()]

        if caliber is not None:
            cal_lower = caliber.lower()
            results = [b for b in results if cal_lower in b.caliber.lower()]

        if min_weight_gr is not None:
            results = [b for b in results if b.weight_gr >= min_weight_gr]

        if max_weight_gr is not None:
            results = [b for b in results if b.weight_gr <= max_weight_gr]

        if bullet_type is not None:
            type_lower = bullet_type.lower()
            results = [b for b in results if type_lower in b.type.lower()]

        if min_bc_g1 is not None:
            results = [b for b in results if b.bc_g1 is not None and b.bc_g1 >= min_bc_g1]

        if max_bc_g1 is not None:
            results = [b for b in results if b.bc_g1 is not None and b.bc_g1 <= max_bc_g1]

        if min_bc_g7 is not None:
            results = [b for b in results if b.bc_g7 is not None and b.bc_g7 >= min_bc_g7]

        if max_bc_g7 is not None:
            results = [b for b in results if b.bc_g7 is not None and b.bc_g7 <= max_bc_g7]

        if query is not None:
            q = query.lower()
            results = [
                b for b in results
                if q in b.manufacturer.lower()
                or q in b.name.lower()
                or q in b.caliber.lower()
                or (b.notes and q in b.notes.lower())
            ]

        return sorted(results, key=lambda b: (b.caliber, b.weight_gr))

    def top_bc(
        self,
        caliber: Optional[str] = None,
        model: str = "g1",
        n: int = 10,
    ) -> List[Bullet]:
        """
        Return the *n* bullets with the highest BC.

        Parameters
        ----------
        caliber:
            Optional caliber filter (partial match).
        model:
            ``"g1"`` or ``"g7"``.
        n:
            Number of results to return.
        """
        if model.lower() == "g7":
            attr = "bc_g7"
        else:
            attr = "bc_g1"

        candidates = self._bullets if caliber is None else self.search(caliber=caliber)
        with_bc = [b for b in candidates if getattr(b, attr) is not None]
        return sorted(with_bc, key=lambda b: getattr(b, attr), reverse=True)[:n]

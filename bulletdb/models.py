"""Data model for a single bullet entry."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Bullet:
    """Represents one bullet with its ballistic properties."""

    id: int
    manufacturer: str
    name: str
    caliber: str
    diameter_in: float
    weight_gr: float
    type: str
    bc_g1: Optional[float]
    bc_g7: Optional[float]
    length_in: Optional[float] = None
    notes: Optional[str] = None

    def __str__(self) -> str:
        bc_g1_str = f"{self.bc_g1:.3f}" if self.bc_g1 is not None else "N/A"
        bc_g7_str = f"{self.bc_g7:.3f}" if self.bc_g7 is not None else "N/A"
        return (
            f"{self.manufacturer} {self.name} {self.caliber} {self.weight_gr}gr"
            f"  G1={bc_g1_str}  G7={bc_g7_str}"
        )

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "manufacturer": self.manufacturer,
            "name": self.name,
            "caliber": self.caliber,
            "diameter_in": self.diameter_in,
            "weight_gr": self.weight_gr,
            "type": self.type,
            "bc_g1": self.bc_g1,
            "bc_g7": self.bc_g7,
            "length_in": self.length_in,
            "notes": self.notes,
        }

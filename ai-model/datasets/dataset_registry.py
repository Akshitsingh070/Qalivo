"""
Dataset Registry
Tracks handwriting dataset sources, commercial licensing verification, and consent policies.
"""
from dataclasses import dataclass
from typing import List, Optional
from enum import Enum


class LicenseType(Enum):
    PUBLIC_DOMAIN = "public_domain"
    RESEARCH_ONLY = "research_only"       # Cannot be used commercially without explicit permission
    COMMERCIAL_OK = "commercial_ok"       # Explicitly permits commercial use
    CUSTOM_CONSENT = "custom_consent"     # Proprietary dataset with signed consent forms
    UNKNOWN = "unknown"


@dataclass
class DatasetInfo:
    name: str
    source_url: str
    license_type: LicenseType
    license_url: str
    commercial_use_ok: bool
    notes: str
    local_path: Optional[str] = None
    is_available: bool = False


KNOWN_DATASETS = [
    DatasetInfo(
        name="IAM Handwriting Database",
        source_url="https://fki.tic.heia-fr.ch/databases/iam-handwriting-database",
        license_type=LicenseType.RESEARCH_ONLY,
        license_url="https://fki.tic.heia-fr.ch/databases/iam-handwriting-database",
        commercial_use_ok=False,
        notes="Standard terms are strictly research/non-commercial. Do not use for commercial training without licensing agreement.",
    ),
    DatasetInfo(
        name="CVL Database",
        source_url="https://cvl.tuwien.ac.at/research/cvl-databases/",
        license_type=LicenseType.RESEARCH_ONLY,
        license_url="https://cvl.tuwien.ac.at/research/cvl-databases/",
        commercial_use_ok=False,
        notes="Academic research permission. Requires commercial licensing clearance before production use.",
    ),
    DatasetInfo(
        name="Qalivo Custom Consented Dataset",
        source_url="internal://handwriting-dataset",
        license_type=LicenseType.CUSTOM_CONSENT,
        license_url="internal/consent_records",
        commercial_use_ok=True,
        notes="Directly collected from consenting volunteers with explicit, signed commercial model training authorization.",
    ),
]


def get_commercially_usable() -> List[DatasetInfo]:
    """Return only datasets verified and cleared for commercial AI training."""
    return [d for d in KNOWN_DATASETS if d.commercial_use_ok]


def audit_licensing():
    """Print licensing audit status for all registered handwriting datasets."""
    print("=== Qalivo Dataset Licensing & Consent Audit ===")
    for d in KNOWN_DATASETS:
        status = "✅ COMMERCIAL PERMITTED" if d.commercial_use_ok else "⚠️ RESEARCH USE ONLY"
        print(f"\n{status} | {d.name}")
        print(f"  Type: {d.license_type.value}")
        print(f"  Notes: {d.notes}")

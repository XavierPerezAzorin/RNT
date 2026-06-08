from pathlib import Path
from typing import List, Dict
import re


COMPANY_NOT_FOUND = "EMPRESA_NO_IDENTIFICADA"
CIF_NOT_FOUND = "CIF_NO_IDENTIFICADO"


def sanitize_folder_name(name: str) -> str:
    name = re.sub(r'[<>:"/\\|?*]', "_", name)
    name = re.sub(r"\s+", " ", name).strip()
    return name[:150] if name else "EMPRESA_SIN_NOMBRE"


def create_company_folders(groups: List[Dict], base_path: Path) -> None:
    base_path.mkdir(parents=True, exist_ok=True)

    first_name_by_cif = {}
    folders_to_create = set()

    for group in groups:
        company = group.get("company", COMPANY_NOT_FOUND)
        cif = group.get("cif", CIF_NOT_FOUND)

        if cif != CIF_NOT_FOUND:
            if cif not in first_name_by_cif and company != COMPANY_NOT_FOUND:
                first_name_by_cif[cif] = company
        else:
            if company != COMPANY_NOT_FOUND:
                folders_to_create.add(sanitize_folder_name(company))

    for cif, company_name in first_name_by_cif.items():
        folders_to_create.add(sanitize_folder_name(company_name))

    for folder_name in folders_to_create:
        (base_path / folder_name).mkdir(exist_ok=True)
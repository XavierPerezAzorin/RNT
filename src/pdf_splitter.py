from pathlib import Path
from typing import List, Dict
from collections import OrderedDict
import re

from pypdf import PdfReader, PdfWriter


COMPANY_NOT_FOUND = "EMPRESA_NO_IDENTIFICADA"
CIF_NOT_FOUND = "CIF_NO_IDENTIFICADO"


def sanitize_name(name: str) -> str:
    name = re.sub(r'[<>:"/\\|?*]', "_", name)
    name = re.sub(r"\s+", " ", name).strip()
    return name[:150] if name else "SIN_NOMBRE"


def extract_period_from_pdf_name(pdf_path: Path) -> str:
    match = re.search(r"RNT_(\d{6})", pdf_path.stem, re.IGNORECASE)
    if match:
        return match.group(1)

    raise ValueError(
        f"No se ha podido extraer el periodo del nombre del PDF: {pdf_path.name}. "
        "Formato esperado: RNT_YYYYMM.pdf"
    )


def build_company_index(pages_data: List[Dict]) -> OrderedDict:
    """
    Agrupa páginas por CIF.
    Usa el primer nombre válido encontrado para ese CIF.
    """
    companies = OrderedDict()

    for item in pages_data:
        page = item["page"]
        company = item.get("company", COMPANY_NOT_FOUND)
        cif = item.get("cif", CIF_NOT_FOUND)

        if cif == CIF_NOT_FOUND:
            continue

        if cif not in companies:
            companies[cif] = {
                "cif": cif,
                "company_name": company if company != COMPANY_NOT_FOUND else None,
                "pages": [],
            }

        if companies[cif]["company_name"] is None and company != COMPANY_NOT_FOUND:
            companies[cif]["company_name"] = company

        companies[cif]["pages"].append(page)

    return companies


def build_output_pdf_name(original_pdf_path: Path, company_name: str | None, cif: str) -> str:
    base_name = sanitize_name(original_pdf_path.stem)

    if company_name:
        return f"{base_name}_{sanitize_name(company_name)}_{sanitize_name(cif)}.pdf"

    return f"{base_name}_{sanitize_name(cif)}.pdf"


def split_pdf_by_company(
    pdf_path: Path,
    pages_data: List[Dict],
    company_folders_path: Path,
    revision_path: Path,
) -> None:
    company_folders_path.mkdir(parents=True, exist_ok=True)
    revision_path.mkdir(parents=True, exist_ok=True)

    period_folder = extract_period_from_pdf_name(pdf_path)

    reader = PdfReader(str(pdf_path))
    companies = build_company_index(pages_data)

    for cif, data in companies.items():
        company_name = data["company_name"]
        writer = PdfWriter()

        for page_number in data["pages"]:
            writer.add_page(reader.pages[page_number - 1])

        output_pdf_name = build_output_pdf_name(pdf_path, company_name, cif)

        if company_name:
            folder_name = sanitize_name(company_name)
            output_folder = company_folders_path / folder_name / period_folder
        else:
            output_folder = revision_path / period_folder

        output_folder.mkdir(parents=True, exist_ok=True)
        output_pdf_path = output_folder / output_pdf_name

        with output_pdf_path.open("wb") as output_file:
            writer.write(output_file)
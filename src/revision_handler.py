from pathlib import Path
import re
from typing import List, Dict
from pypdf import PdfReader, PdfWriter


COMPANY_NOT_FOUND = "EMPRESA_NO_IDENTIFICADA"
CIF_NOT_FOUND = "CIF_NO_IDENTIFICADO"


def get_unidentified_pages(pages_data: List[Dict]) -> List[Dict]:
    return [
        item for item in pages_data
        if item.get("company") == COMPANY_NOT_FOUND and item.get("cif") == CIF_NOT_FOUND
    ]


def extract_period_from_pdf_name(pdf_path: Path) -> str:
    match = re.search(r"RNT_(\d{6})", pdf_path.stem, re.IGNORECASE)
    if match:
        return match.group(1)

    raise ValueError(
        f"No se ha podido extraer el periodo del nombre del PDF: {pdf_path.name}. "
        "Formato esperado: RNT_YYYYMM.pdf"
    )

def create_pdf_from_pages(pdf_path: Path, page_items: List[Dict], output_pdf_path: Path) -> None:
    if not page_items:
        return

    output_pdf_path.parent.mkdir(parents=True, exist_ok=True)

    reader = PdfReader(str(pdf_path))
    writer = PdfWriter()

    for item in page_items:
        writer.add_page(reader.pages[item["page"] - 1])

    with output_pdf_path.open("wb") as f:
        writer.write(f)


def create_revision_pdfs(pdf_path: Path, pages_data: List[Dict], revision_base_path: Path) -> None:
    unidentified_pages = get_unidentified_pages(pages_data)

    if not unidentified_pages:
        return

    period_folder = extract_period_from_pdf_name(pdf_path)

    create_pdf_from_pages(
        pdf_path=pdf_path,
        page_items=unidentified_pages,
        output_pdf_path=revision_base_path / period_folder / "SIN_IDENTIFICAR" / "SIN_IDENTIFICAR.pdf",
    )
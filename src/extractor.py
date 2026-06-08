from pathlib import Path
from typing import List, Dict, Optional, Tuple
import re

import pdfplumber
from tqdm import tqdm


COMPANY_NOT_FOUND = "EMPRESA_NO_IDENTIFICADA"
CIF_NOT_FOUND = "CIF_NO_IDENTIFICADO"


def normalize_text(text: str) -> str:
    text = text.replace("\xa0", " ")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def normalize_company_name(company: str) -> str:
    company = normalize_text(company).upper()
    company = company.replace("S.L.", "SL")
    company = company.replace("S. L.", "SL")
    company = company.replace("S.A.", "SA")
    company = company.replace("S. A.", "SA")
    return company.strip()


def extract_company_name(text: str) -> Optional[str]:
    text = normalize_text(text)

    patterns = [
        r"Raz[oó]n social\s+(.*?)\s+C[oó]digo de empresario",
        r"Raz[oó]n social\s*:\s*(.*?)\s+C[oó]digo de empresario",
        r"Raz[oó]n social\s*-\s*(.*?)\s+C[oó]digo de empresario",
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            company = normalize_text(match.group(1))
            if company:
                return company

    return None


def extract_cif(text: str) -> Optional[str]:
    """
    Extrae el identificador fiscal después de 'de empresario X 0'
    sin asumir un formato único estricto.

    Ejemplos válidos:
    - 9 0A58549056   -> A58549056
    - 9 0N0028124F   -> N0028124F
    """

    text = normalize_text(text)

    patterns = [
        r"de empresario\s*\d\s*0\s*([A-Z0-9][A-Z0-9\s]{7,20}?)(?=\s*C[oó]digo cuenta cotizaci[oó]n|\s*N[uú]mero de la liquidaci[oó]n|\s*Periodo de liquidaci[oó]n|$)",
        r"empresario\s*\d\s*0\s*([A-Z0-9][A-Z0-9\s]{7,20}?)(?=\s*C[oó]digo cuenta cotizaci[oó]n|\s*N[uú]mero de la liquidaci[oó]n|\s*Periodo de liquidaci[oó]n|$)",
        r"\b\d\s*0\s*([A-Z0-9][A-Z0-9\s]{7,20}?)(?=\s*C[oó]digo cuenta cotizaci[oó]n|\s*N[uú]mero de la liquidaci[oó]n|\s*Periodo de liquidaci[oó]n|$)",
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            value = match.group(1).upper()
            value = re.sub(r"[^A-Z0-9\s]", "", value)
            value = re.sub(r"\s+", "", value)

            if 8 <= len(value) <= 15:
                return value

    return None

def adjust_confidence(company: Optional[str], cif: Optional[str]) -> float:
    score = 0.0

    if company:
        score += 0.45

    if cif:
        score += 0.50

    if company and cif:
        score += 0.05

    return min(score, 1.0)


def detect_company_data(page_text: str) -> Tuple[Optional[str], Optional[str], float, str]:
    if not page_text:
        return None, None, 0.0, "empty_text"

    text = normalize_text(page_text)

    company = extract_company_name(text)
    cif = extract_cif(text)
    confidence = adjust_confidence(company, cif)

    if company and cif:
        return company, cif, confidence, "company_and_cif"
    if company:
        return company, None, confidence, "company_only"
    if cif:
        return None, cif, confidence, "cif_only"

    return None, None, 0.0, "not_found"


def extract_pages_companies(pdf_path: Path) -> List[Dict]:
    results: List[Dict] = []

    with pdfplumber.open(pdf_path) as pdf:
        for idx, page in enumerate(tqdm(pdf.pages, desc="Procesando PDF", unit="página"), start=1):
            text = page.extract_text() or ""
            company, cif, confidence, detection_method = detect_company_data(text)

            results.append(
                {
                    "page": idx,
                    "company": company or COMPANY_NOT_FOUND,
                    "cif": cif or CIF_NOT_FOUND,
                    "company_key": cif or normalize_company_name(company or COMPANY_NOT_FOUND),
                    "confidence": round(confidence, 4),
                    "detection_method": detection_method,
                    "text_preview": text[:500],
                }
            )

    return results
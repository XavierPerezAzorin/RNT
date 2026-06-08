from pathlib import Path
import argparse

from src.extractor import extract_pages_companies
from src.grouper import group_consecutive_pages_by_company
from src.folder_creator import create_company_folders
from src.pdf_splitter import split_pdf_by_company
from src.revision_handler import create_revision_pdfs
from src.reporter import (
    export_pages_report,
    calculate_batch_metrics,
    export_batch_report,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Procesa un PDF RNT, crea carpetas por empresa y divide el PDF por CIF."
    )

    parser.add_argument(
        "--pdf",
        required=True,
        help="Ruta completa o relativa al PDF RNT de entrada.",
    )
    parser.add_argument(
        "--output",
        default="output",
        help="Directorio base de salida. Por defecto: output",
    )
    parser.add_argument(
        "--companies-dir",
        default="company_folders",
        help="Nombre de la carpeta de empresas dentro de output. Por defecto: company_folders",
    )
    parser.add_argument(
        "--reports-dir",
        default="reports",
        help="Nombre de la carpeta de reportes dentro de output. Por defecto: reports",
    )
    parser.add_argument(
        "--revision-dir",
        default="Revision",
        help="Nombre de la carpeta de revisión dentro de output. Por defecto: Revision",
    )

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    pdf_path = Path(args.pdf)
    output_base = Path(args.output)
    company_folders_path = output_base / args.companies_dir
    reports_path = output_base / args.reports_dir
    revision_path = output_base / args.revision_dir

    if not pdf_path.exists():
        raise FileNotFoundError(f"No se encuentra el PDF: {pdf_path}")

    output_base.mkdir(parents=True, exist_ok=True)
    company_folders_path.mkdir(parents=True, exist_ok=True)
    reports_path.mkdir(parents=True, exist_ok=True)
    revision_path.mkdir(parents=True, exist_ok=True)

    pages_data = extract_pages_companies(pdf_path)
    groups = group_consecutive_pages_by_company(pages_data)

    create_company_folders(groups, company_folders_path)

    split_pdf_by_company(
        pdf_path=pdf_path,
        pages_data=pages_data,
        company_folders_path=company_folders_path,
        revision_path=revision_path,
    )

    create_revision_pdfs(
        pdf_path=pdf_path,
        pages_data=pages_data,
        revision_base_path=revision_path,
    )

    export_pages_report(pages_data, reports_path / "pages_report.csv")

    metrics = calculate_batch_metrics(
        pages_data=pages_data,
        groups=groups,
        pdf_name=pdf_path.name,
    )
    export_batch_report(metrics, reports_path / "batch_report.txt")

    print("Proceso completado")
    print(f"PDF procesado: {pdf_path}")
    print(f"Salida base: {output_base}")
    print(f"Páginas analizadas: {metrics['total_pages']}")
    print(f"Bloques detectados: {metrics['detected_blocks']}")
    print(f"Empresas únicas por CIF: {metrics['unique_companies']}")
    print(f"Páginas con CIF: {metrics['pages_with_cif']}")
    print(f"Páginas sin identificar: {metrics['unidentified_pages']}")
    print(f"Score global batch: {metrics['batch_confidence_score']}/100")


if __name__ == "__main__":
    main()
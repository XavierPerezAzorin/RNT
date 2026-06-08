import csv
from pathlib import Path
from typing import List, Dict
from collections import Counter
from datetime import datetime


COMPANY_NOT_FOUND = "EMPRESA_NO_IDENTIFICADA"
CIF_NOT_FOUND = "CIF_NO_IDENTIFICADO"


def export_pages_report(pages_data: List[Dict], output_file: Path) -> None:
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with output_file.open("w", newline="", encoding="utf-8-sig") as csvfile:
        writer = csv.DictWriter(
            csvfile,
            fieldnames=[
                "page",
                "company",
                "cif",
                "company_key",
                "confidence",
                "detection_method",
                "text_preview",
            ],
        )
        writer.writeheader()
        writer.writerows(pages_data)


def _truncate_text(value: str, max_length: int = 180) -> str:
    if not value:
        return ""
    value = value.replace("\n", " ").replace("\r", " ").strip()
    return value if len(value) <= max_length else value[:max_length] + "..."


def calculate_batch_metrics(pages_data: List[Dict], groups: List[Dict], pdf_name: str) -> Dict:
    total_pages = len(pages_data)

    identified_pages = sum(
        1 for item in pages_data
        if item["company"] != COMPANY_NOT_FOUND
    )
    unidentified_pages = total_pages - identified_pages

    pages_with_cif = sum(
        1 for item in pages_data
        if item["cif"] != CIF_NOT_FOUND
    )

    identification_rate = (identified_pages / total_pages * 100) if total_pages else 0.0
    cif_detection_rate = (pages_with_cif / total_pages * 100) if total_pages else 0.0

    confidences = [item["confidence"] for item in pages_data if item["confidence"] > 0]
    avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0
    min_confidence = min(confidences) if confidences else 0.0
    max_confidence = max(confidences) if confidences else 0.0

    unidentified_pages_list = [
        item["page"]
        for item in pages_data
        if item["company"] == COMPANY_NOT_FOUND
    ]

    pages_with_name_but_without_cif = [
        item["page"]
        for item in pages_data
        if item["company"] != COMPANY_NOT_FOUND and item["cif"] == CIF_NOT_FOUND
    ]

    pages_cif_only = [
        item["page"]
        for item in pages_data
        if item["detection_method"] == "cif_only"
    ]

    low_conf_threshold = 0.80
    low_conf_pages = [
        item["page"]
        for item in pages_data
        if 0 < item["confidence"] < low_conf_threshold
    ]

    unique_company_keys = {
        item["company_key"]
        for item in pages_data
        if item["company_key"] not in {COMPANY_NOT_FOUND, CIF_NOT_FOUND}
    }
    unique_companies = len(unique_company_keys)

    company_counter = Counter(
        f"{item['company']} | {item['cif']}"
        for item in pages_data
        if item["company"] != COMPANY_NOT_FOUND
    )

    detection_method_counter = Counter(item["detection_method"] for item in pages_data)

    batch_confidence_score = (
        (cif_detection_rate * 0.60) +
        (identification_rate * 0.20) +
        (avg_confidence * 100 * 0.20)
    )

    detailed_unidentified = [
        {
            "page": item["page"],
            "company": item["company"],
            "cif": item["cif"],
            "detection_method": item["detection_method"],
            "confidence": item["confidence"],
            "text_preview": _truncate_text(item.get("text_preview", "")),
        }
        for item in pages_data
        if item["company"] == COMPANY_NOT_FOUND
    ]

    detailed_cif_only = [
        {
            "page": item["page"],
            "company": item["company"],
            "cif": item["cif"],
            "detection_method": item["detection_method"],
            "confidence": item["confidence"],
            "text_preview": _truncate_text(item.get("text_preview", "")),
        }
        for item in pages_data
        if item["detection_method"] == "cif_only"
    ]

    detailed_name_without_cif = [
        {
            "page": item["page"],
            "company": item["company"],
            "cif": item["cif"],
            "detection_method": item["detection_method"],
            "confidence": item["confidence"],
            "text_preview": _truncate_text(item.get("text_preview", "")),
        }
        for item in pages_data
        if item["company"] != COMPANY_NOT_FOUND and item["cif"] == CIF_NOT_FOUND
    ]

    return {
        "pdf_name": pdf_name,
        "execution_datetime": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total_pages": total_pages,
        "identified_pages": identified_pages,
        "unidentified_pages": unidentified_pages,
        "pages_with_cif": pages_with_cif,
        "pages_without_cif": total_pages - pages_with_cif,
        "identification_rate": round(identification_rate, 2),
        "cif_detection_rate": round(cif_detection_rate, 2),
        "unique_companies": unique_companies,
        "detected_blocks": len(groups),
        "avg_confidence": round(avg_confidence, 4),
        "min_confidence": round(min_confidence, 4),
        "max_confidence": round(max_confidence, 4),
        "low_conf_threshold": low_conf_threshold,
        "low_conf_pages": low_conf_pages,
        "unidentified_pages_list": unidentified_pages_list,
        "pages_with_name_but_without_cif": pages_with_name_but_without_cif,
        "pages_cif_only": pages_cif_only,
        "detailed_unidentified": detailed_unidentified,
        "detailed_cif_only": detailed_cif_only,
        "detailed_name_without_cif": detailed_name_without_cif,
        "top_companies": company_counter.most_common(10),
        "detection_methods": dict(detection_method_counter),
        "batch_confidence_score": round(batch_confidence_score, 2),
    }


def export_batch_report(metrics: Dict, output_file: Path) -> None:
    output_file.parent.mkdir(parents=True, exist_ok=True)

    lines = [
        "============================================================",
        "RNT BATCH REPORT",
        "============================================================",
        f"Archivo procesado           : {metrics['pdf_name']}",
        f"Fecha ejecución             : {metrics['execution_datetime']}",
        "",
        "-------------------- MÉTRICAS GENERALES --------------------",
        f"Páginas totales             : {metrics['total_pages']}",
        f"Páginas identificadas       : {metrics['identified_pages']}",
        f"Páginas no identificadas    : {metrics['unidentified_pages']}",
        f"Páginas con CIF             : {metrics['pages_with_cif']}",
        f"Páginas sin CIF             : {metrics['pages_without_cif']}",
        f"% identificación nombre     : {metrics['identification_rate']}%",
        f"% detección CIF             : {metrics['cif_detection_rate']}%",
        f"Empresas únicas por CIF     : {metrics['unique_companies']}",
        f"Bloques detectados          : {metrics['detected_blocks']}",
        "",
        "-------------------- CONFIANZA -----------------------------",
        f"Score global batch          : {metrics['batch_confidence_score']}/100",
        f"Confianza media             : {metrics['avg_confidence']}",
        f"Confianza mínima            : {metrics['min_confidence']}",
        f"Confianza máxima            : {metrics['max_confidence']}",
        f"Umbral confianza baja       : {metrics['low_conf_threshold']}",
        "",
        "-------------------- PÁGINAS A REVISAR ---------------------",
        f"Páginas no identificadas    : {metrics['unidentified_pages_list'] or 'Ninguna'}",
        f"Páginas con nombre sin CIF  : {metrics['pages_with_name_but_without_cif'] or 'Ninguna'}",
        f"Páginas con CIF_only        : {metrics['pages_cif_only'] or 'Ninguna'}",
        f"Páginas confianza baja      : {metrics['low_conf_pages'] or 'Ninguna'}",
        "",
        "-------------------- MÉTODOS DE DETECCIÓN ------------------",
    ]

    if metrics["detection_methods"]:
        for method, count in sorted(metrics["detection_methods"].items(), key=lambda x: x[0]):
            lines.append(f"- {method}: {count}")
    else:
        lines.append("No hay métodos registrados.")

    lines.extend(
        [
            "",
            "-------------------- DETALLE: NO IDENTIFICADAS ------------",
        ]
    )

    if metrics["detailed_unidentified"]:
        for item in metrics["detailed_unidentified"]:
            lines.append(
                f"- Página {item['page']} | company={item['company']} | cif={item['cif']} | "
                f"method={item['detection_method']} | confidence={item['confidence']}"
            )
            lines.append(f"  preview: {item['text_preview']}")
    else:
        lines.append("Ninguna.")

    lines.extend(
        [
            "",
            "-------------------- DETALLE: CIF_ONLY ---------------------",
        ]
    )

    if metrics["detailed_cif_only"]:
        for item in metrics["detailed_cif_only"]:
            lines.append(
                f"- Página {item['page']} | company={item['company']} | cif={item['cif']} | "
                f"method={item['detection_method']} | confidence={item['confidence']}"
            )
            lines.append(f"  preview: {item['text_preview']}")
    else:
        lines.append("Ninguna.")

    lines.extend(
        [
            "",
            "-------------------- DETALLE: NOMBRE SIN CIF --------------",
        ]
    )

    if metrics["detailed_name_without_cif"]:
        for item in metrics["detailed_name_without_cif"]:
            lines.append(
                f"- Página {item['page']} | company={item['company']} | cif={item['cif']} | "
                f"method={item['detection_method']} | confidence={item['confidence']}"
            )
            lines.append(f"  preview: {item['text_preview']}")
    else:
        lines.append("Ninguna.")

    lines.extend(
        [
            "",
            "-------------------- TOP EMPRESAS --------------------------",
        ]
    )

    if metrics["top_companies"]:
        for company, count in metrics["top_companies"]:
            lines.append(f"- {company}: {count} páginas")
    else:
        lines.append("No hay empresas detectadas.")

    lines.extend(
        [
            "",
            "============================================================",
            "FIN DEL REPORTE",
            "============================================================",
        ]
    )

    output_file.write_text("\n".join(lines), encoding="utf-8")
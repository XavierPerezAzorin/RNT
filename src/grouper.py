from typing import List, Dict


def group_consecutive_pages_by_company(pages_data: List[Dict]) -> List[Dict]:
    if not pages_data:
        return []

    groups: List[Dict] = []
    current = {
        "company": pages_data[0]["company"],
        "cif": pages_data[0]["cif"],
        "company_key": pages_data[0]["company_key"],
        "start_page": pages_data[0]["page"],
        "end_page": pages_data[0]["page"],
        "pages": [pages_data[0]["page"]],
    }

    for item in pages_data[1:]:
        if item["company_key"] == current["company_key"]:
            current["end_page"] = item["page"]
            current["pages"].append(item["page"])
        else:
            groups.append(current)
            current = {
                "company": item["company"],
                "cif": item["cif"],
                "company_key": item["company_key"],
                "start_page": item["page"],
                "end_page": item["page"],
                "pages": [item["page"]],
            }

    groups.append(current)
    return groups
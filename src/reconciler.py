import re

def reconcile_invoice(contract_text: str, invoice_text: str) -> dict:
    # Extract line items: "Item Name: $Price" or "Item Name - $Price"
    def parse_rates(txt):
        rates = {}
        for line in txt.splitlines():
            m = re.search(r"([A-Za-z0-9 _-]+?)[:\-]\s*\$?(\d+(?:\.\d+)?)", line)
            if m:
                rates[m.group(1).strip().lower()] = float(m.group(2))
        return rates

    contract = parse_rates(contract_text)
    invoice = parse_rates(invoice_text)
    discrepancies = []
    total_overcharge = 0.0

    for item, inv_price in invoice.items():
        if item not in contract:
            discrepancies.append({"item": item, "issue": "UNCONTRACTED_ITEM", "billed": inv_price, "contracted": 0.0, "overcharge": inv_price})
            total_overcharge += inv_price
        elif inv_price > contract[item]:
            diff = round(inv_price - contract[item], 2)
            discrepancies.append({"item": item, "issue": "OVERCHARGE", "billed": inv_price, "contracted": contract[item], "overcharge": diff})
            total_overcharge += diff

    return {
        "status": "FAIL_OVERCHARGE_DETECTED" if discrepancies else "PASS_CLEAN",
        "total_overcharge_usd": round(total_overcharge, 2),
        "discrepancies": discrepancies,
    }

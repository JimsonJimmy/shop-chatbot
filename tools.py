PRICES = {
    "flat tire front": "18 euros",
    "flat tire rear": "22 euros",
    "flat tire rear (hub gears)": "30 euros",
    "brake pads per wheel": "25 euros + parts",
    "gear adjustment": "18 euros",
    "chain": "18 euros + parts",
    "basic service": "69 euros",
    "full service": "99 euros",
    "kids bike service": "39 euros",
    "e-bike service": "109 euros",
    "winter storage": "45 euros",
}


def get_price(service):
    key = service.lower().strip()
    if key in PRICES:
        return f"{key}: {PRICES[key]} (prices include VAT, parts extra)"
    return f"No price listed for '{service}'. Please ask Markus."
"""ARA 1206 core: queue bottleneck diagnosis. Pure, deterministic.

Utilization = arrivals_per_hour * avg_handle_min / 60 / agents.
Bottleneck score (0-100) blends utilization, abandonment, wait and reopening.
"""
DEMO = {'queues': [{'name': 'Billing', 'arrivals_per_hour': 42, 'agents': 6, 'avg_handle_min': 9, 'abandon_pct': 12, 'avg_wait_min': 14, 'reopen_pct': 8}, {'name': 'Technical', 'arrivals_per_hour': 25, 'agents': 8, 'avg_handle_min': 15, 'abandon_pct': 6, 'avg_wait_min': 9, 'reopen_pct': 14}, {'name': 'Sales', 'arrivals_per_hour': 60, 'agents': 10, 'avg_handle_min': 6, 'abandon_pct': 4, 'avg_wait_min': 3, 'reopen_pct': 2}, {'name': 'Retention', 'arrivals_per_hour': 12, 'agents': 3, 'avg_handle_min': 18, 'abandon_pct': 18, 'avg_wait_min': 21, 'reopen_pct': 10}]}

def _r1(x): return round(x * 10) / 10

def diagnose(data):
    queues = (data or {}).get("queues")
    if not queues:
        raise ValueError("expected {queues: [..]} with at least one queue")
    items = []
    for q in queues:
        for k in ("name", "arrivals_per_hour", "agents", "avg_handle_min",
                  "abandon_pct", "avg_wait_min", "reopen_pct"):
            if k not in q:
                raise ValueError(f"queue missing {k}")
        if q["agents"] <= 0 or q["arrivals_per_hour"] < 0 or q["avg_handle_min"] <= 0:
            raise ValueError(f"invalid capacity numbers on {q['name']}")
        util = q["arrivals_per_hour"] * q["avg_handle_min"] / 60 / q["agents"] * 100
        score = min(100.0, 0.55 * min(util, 130) + 1.6 * q["abandon_pct"]
                    + 0.7 * min(q["avg_wait_min"], 30) + 0.9 * q["reopen_pct"])
        recs = []
        if util >= 90: recs.append("add_capacity_or_deflect_demand")
        if q["avg_handle_min"] >= 15: recs.append("reduce_handle_time_with_guides")
        if q["abandon_pct"] >= 10: recs.append("offer_callback_or_virtual_queue")
        if q["reopen_pct"] >= 10: recs.append("quality_review_first_resolution")
        if not recs: recs.append("healthy_keep_monitoring")
        level = "critical" if score >= 70 else "warning" if score >= 45 else "ok"
        items.append({"title": q["name"], "group": level,
                       "detail": (f"util {_r1(util)}% · abandon {q['abandon_pct']}% · "
                                  f"wait {q['avg_wait_min']}min · reopen {q['reopen_pct']}% · "
                                  + ", ".join(recs)),
                       "value": _r1(util), "score": _r1(score),
                       "recommendations": recs, "level": level})
    items.sort(key=lambda i: (-i["score"], i["title"]))
    return {"agente": "ara1206",
            "summary": {"queues": len(items),
                         "avg_utilization_pct": _r1(sum(i["value"] for i in items) / len(items)),
                         "overloaded": sum(1 for i in items if i["value"] >= 90),
                         "avg_abandon_pct": _r1(sum(q["abandon_pct"] for q in queues) / len(queues)),
                         "worst_score": items[0]["score"]},
            "items": items}

def grafico_svg():
    items = diagnose(DEMO)["items"]
    rows = []
    for i, it in enumerate(items):
        w = min(520, round(it["value"] / 100 * 520))
        color = "#f87171" if it["level"] == "critical" else "#facc15" if it["level"] == "warning" else "#fb7185"
        rows.append(f'<text x="24" y="{86 + i*44}" fill="#fdf0f2" font-family="sans-serif" font-size="15">{it["title"]}</text>'
                    f'<rect x="210" y="{68 + i*44}" width="{w}" height="22" rx="11" fill="{color}"/>'
                    f'<text x="{222 + w}" y="{86 + i*44}" fill="#c4a9b0" font-family="sans-serif" font-size="14">{it["value"]}% utilization</text>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 %d">\n'
            '<rect width="100%%" height="100%%" fill="#1a0b10"/>\n'
            '<text x="24" y="42" fill="#fb7185" font-family="sans-serif" font-size="24" font-weight="bold">'
            'ARA 1206 · Queue utilization (%%)</text>\n%s\n</svg>\n'
            % (90 + len(items) * 44, "\n".join(rows)))

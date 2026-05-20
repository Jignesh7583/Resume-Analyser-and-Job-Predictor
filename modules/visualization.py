def prepare_chart_data(match_result):
    labels = ["Matched Skills", "Missing Skills"]
    values = [len(match_result["matched"]), len(match_result["missing_skills"])]

    chart_data = {
        "labels": labels,
        "datasets": [{
            "label": "Skill Comparison",
            "data": values,
            "backgroundColor": ["#4CAF50", "#FF5722"]
        }]
    }
    return chart_data

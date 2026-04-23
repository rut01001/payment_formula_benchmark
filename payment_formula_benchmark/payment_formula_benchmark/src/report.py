from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path
from typing import Dict, List


def create_report(csv_path: str = "results/benchmark_results.csv", report_path: str = "results/summary_report.md") -> Path:
    csv_file = Path(csv_path)
    output = Path(report_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    with csv_file.open("r", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    valid = [r for r in rows if r["status"] == "OK" and r["avg_ms"]]
    by_engine: Dict[str, List[float]] = defaultdict(list)
    for r in valid:
        by_engine[r["engine"]].append(float(r["avg_ms"]))

    engine_summary = []
    for engine, values in by_engine.items():
        engine_summary.append((engine, sum(values) / len(values)))
    engine_summary.sort(key=lambda x: x[1])

    lines = []
    lines.append("# דוח השוואת פתרונות לחישוב נוסחאות דינמיות")
    lines.append("")
    lines.append("## מטרת הבדיקה")
    lines.append("בדיקת מספר שיטות לחישוב נוסחאות דינמיות שמגיעות בזמן ריצה, למשל מטבלאות במסד נתונים, והשוואת זמני הביצוע שלהן.")
    lines.append("")
    lines.append("## השיטות שנבדקו")
    lines.append("1. `01_safe_ast_interpreter` — פירוש ידני של עץ AST. בטוח וברור, אך איטי יותר.")
    lines.append("2. `02_compiled_safe_eval` — ולידציה בטוחה של הנוסחה ואז הרצה מקומפלת. בדרך כלל מהיר וגמיש.")
    lines.append("3. `03_sympy_lambdify` — שימוש ב־Sympy לתרגום נוסחה מתמטית לפונקציה. מתאים מאוד לנוסחאות מתמטיות, אך בדמו הנוכחי לא תומך ב־if().")
    lines.append("")
    lines.append("## סיכום ממוצע לפי שיטה")
    lines.append("| מקום | שיטה | ממוצע זמן ריצה במילישניות |")
    lines.append("|---:|---|---:|")
    for i, (engine, avg) in enumerate(engine_summary, start=1):
        lines.append(f"| {i} | `{engine}` | {avg:.3f} |")
    lines.append("")
    lines.append("## תוצאות מפורטות")
    lines.append("| נוסחה | שיטה | סטטוס | ממוצע ms | מינימום ms | מקסימום ms |")
    lines.append("|---|---|---|---:|---:|---:|")
    for r in rows:
        lines.append(f"| `{r['formula_name']}` | `{r['engine']}` | {r['status']} | {r['avg_ms']} | {r['min_ms']} | {r['max_ms']} |")
    lines.append("")
    lines.append("## מסקנה")
    if engine_summary:
        best = engine_summary[0][0]
        lines.append(f"לפי תוצאות הריצה, השיטה המהירה ביותר במדגם זה היא `{best}`.")
        lines.append("במערכת תשלומים אמיתית מומלץ לשלב בין מהירות לבטיחות: לשמור נוסחאות במסד הנתונים, לבצע ולידציה לנוסחה, לקמפל אותה פעם אחת, ולשמור cache לפי מזהה נוסחה/תאריך תוקף/סוג תשלום.")
    else:
        lines.append("לא נמצאו תוצאות תקינות להשוואה.")
    lines.append("")
    lines.append("## המלצה ארכיטקטונית")
    lines.append("- טבלת נוסחאות עם שדות: `FormulaId`, `PaymentType`, `FormulaText`, `ValidFrom`, `ValidTo`, `Priority`, `IsActive`.")
    lines.append("- טעינת נוסחה לפי סוג תשלום ותאריך.")
    lines.append("- קימפול ושמירה ב־cache כדי לא לפרסר כל פעם מחדש.")
    lines.append("- שמירת תוצאת benchmark ל־CSV בכל שינוי גרסה של מנוע החישוב.")

    output.write_text("\n".join(lines), encoding="utf-8")
    return output

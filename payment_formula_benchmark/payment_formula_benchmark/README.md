# Payment Formula Benchmark

פרויקט לדוגמה עבור מבדק פיתוח: חישוב נוסחאות תשלום דינמיות והשוואת ביצועים בין 3 שיטות.

## מה הפרויקט עושה?

- מייצר נתוני דוגמה עבור `data_t` עם השדות `a`, `b`, `c`, `d`.
- מחשב נוסחאות פשוטות, מורכבות ונוסחאות עם תנאי `if()`.
- מריץ 3 מנועי חישוב שונים.
- שומר תוצאות ריצה לקובץ CSV.
- יוצר דוח מסכם Markdown.

## השיטות בפרויקט

1. `SafeAstInterpreterEngine`  
   קורא את הנוסחה כ־AST ומחשב ידנית. בטוח, אבל יחסית איטי.

2. `CompiledSafeEvalEngine`  
   מבצע ולידציה ל־AST, מקמפל פעם אחת, ואז מחשב מהר יותר.

3. `SympyLambdifyEngine`  
   משתמש ב־Sympy וב־lambdify. מתאים לנוסחאות מתמטיות. בדמו הנוכחי נוסחאות עם `if()` מסומנות כ־SKIPPED.

## התקנה והרצה

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

בלינוקס/מק:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

## קבצי תוצאה

לאחר הריצה יווצרו:

```text
results/benchmark_results.csv
results/summary_report.md
```

## איפה מוסיפים נוסחאות?

בקובץ:

```text
src/benchmark.py
```

בתוך המילון `FORMULAS`.

לדוגמה:

```python
"new_formula": "if(a > 10, sqrt(c^2 + d^2), b / 2)"
```

## הערה חשובה על אבטחה

אין להשתמש ב־`eval()` ישירות על טקסט שמגיע ממשתמש או ממסד נתונים.  
בפרויקט הזה יש ולידציה לפני הרצה, ורק פונקציות/משתנים שאושרו מראש יכולים לרוץ.

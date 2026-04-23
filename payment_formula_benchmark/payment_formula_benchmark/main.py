from src.benchmark import benchmark
from src.report import create_report


if __name__ == "__main__":
    csv_path = benchmark(row_count=50_000, iterations=3)
    report_path = create_report(str(csv_path))
    print(f"Benchmark results: {csv_path}")
    print(f"Summary report: {report_path}")

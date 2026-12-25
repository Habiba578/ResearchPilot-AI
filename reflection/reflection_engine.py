

class ReflectionEngine:

    def review_search_results(self, result):

        issues = []
        papers = result.get("papers", [])

        # Check 1: Empty results
        if not papers:
            issues.append("No research papers found.")

        # Check 2: Missing titles
        for paper in papers:
            if not paper.get("title"):
                issues.append("A paper has a missing title.")

        # Check 3: Missing publication year
        for paper in papers:
            if not paper.get("year"):
                issues.append(
                    f"Publication year missing: {paper.get('title')}"
                )

        # Check 4: Duplicate titles
        titles = [
            paper.get("title", "").strip().lower()
            for paper in papers
        ]

        if len(titles) != len(set(titles)):
            issues.append("Duplicate research papers detected.")

        if issues:
            return {
                "passed": False,
                "issues": issues,
                "message": "Reflection found some issues."
            }

        return {
            "passed": True,
            "issues": [],
            "message": "Research results passed reflection checks."
        }

    # NEW: Math result reflection
    def review_math_result(self, result):

        issues = []

        if not result.get("success", False):
            issues.append("Math calculation was not successful.")

        answer = result.get("answer")

        if type(answer) not in (int, float):
            issues.append("Math result is not a valid number.")

        if isinstance(answer, float):
            import math
            if not math.isfinite(answer):
                issues.append("Math result is not finite.")

        if issues:
            return {
                "passed": False,
                "issues": issues,
                "message": "Math result failed reflection checks."
            }

        return {
            "passed": True,
            "issues": [],
            "message": "Math result passed reflection checks."
        }


class SourceValidator:

    def validate_sources(self, papers):
        valid_sources = []
        invalid_sources = []

        for paper in papers:
            issues = []

            if not paper.get("title"):
                issues.append("Missing paper title.")

            if not paper.get("authors"):
                issues.append("Authors information unavailable.")

            if not paper.get("doi"):
                issues.append("DOI unavailable.")

            if issues:
                invalid_sources.append({
                    "paper": paper,
                    "issues": issues
                })
            else:
                valid_sources.append(paper)

        return {
            "valid_sources": valid_sources,
            "invalid_sources": invalid_sources,
            "valid_count": len(valid_sources),
            "invalid_count": len(invalid_sources)
        }

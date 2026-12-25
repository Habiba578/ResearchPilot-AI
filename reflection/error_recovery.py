

class ErrorRecovery:

    def __init__(self, max_attempts=2):
        self.max_attempts = max_attempts

    def recover_search(self, original_query, issues, attempt):

        if attempt >= self.max_attempts:
            return {
                "retry": False,
                "query": original_query,
                "message": "Maximum recovery attempts reached."
            }

        words = original_query.strip().split()

        if len(words) > 1:
            simplified_query = " ".join(words[:-1])
        else:
            return {
                "retry": False,
                "query": original_query,
                "message": "Query cannot be simplified further."
            }

        return {
            "retry": True,
            "query": simplified_query,
            "message": (
                f"Recovery attempt {attempt + 1}: "
                "retrying with simplified query."
            )
        }

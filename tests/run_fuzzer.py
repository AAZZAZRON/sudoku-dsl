from src.pass_manager import PassManager
from src.compiler_pass.exceptions import CompilerPassException
from tests.fuzz.fuzzer import Fuzzer


def run_fuzzer(iterations: int = 10000, depth: int = 10):
    fuzzer = Fuzzer()
    failures = []

    for i in range(iterations):
        ast = fuzzer.generateAST(depth)
        try:
            PassManager().run(ast, debug=True)
        except CompilerPassException:
            continue
        except Exception as e:
            failures.append((i, ast, e))

    print(f"Ran {iterations} iterations: {len(failures)} failed")
    for i, ast, e in failures:
        print(f"\n[{i}] {type(e).__name__}: {e}")
        print(f"    input: {ast}")

    return failures


if __name__ == "__main__":
    run_fuzzer()

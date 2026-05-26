import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def main() -> None:
    eval_script = Path(__file__).resolve().parent.parent / "eval" / "run_eval.py"
    single_mode = "--single" in sys.argv

    cmd = [sys.executable, str(eval_script)]
    if not single_mode:
        cmd.append("--compare")

    print("Step 8: RAG 检索评估（Recall@K）")
    print("-" * 40)
    result = subprocess.run(cmd, check=False)
    if result.returncode == 0:
        print("\n✓ Step 8 完成")
        print("  提示: python eval/run_eval.py --no-reranker --no-hybrid 可单独测 baseline")
        print("  提示: python steps/step8_run_eval.py --single 仅评估当前 .env 配置")
    sys.exit(result.returncode)


if __name__ == "__main__":
    main()

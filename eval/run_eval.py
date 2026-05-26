"""RAG retrieval evaluation — Recall@K against eval/questions.json."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from langchain_core.documents import Document

from src.config import RETRIEVAL_K, USE_HYBRID, USE_RERANKER
from src.vector_store import get_collection_count, retrieve_documents

DEFAULT_QUESTIONS_PATH = Path(__file__).parent / "questions.json"


@dataclass
class EvalEntry:
    question: str
    expected_sources: list[str]
    expected_answer_contains: list[str] | None = None
    negative: bool = False


@dataclass
class QuestionResult:
    question: str # 问题
    expected_sources: list[str] # 期望来源
    retrieved_sources: list[str] # 检索到的来源
    hit: bool # 是否命中
    hit_source: str | None # 命中来源
    negative: bool # 是否为负样本


@dataclass
class EvalSummary:
    label: str # 标签
    k: int # Top-K
    use_reranker: bool # 是否使用reranker
    use_hybrid: bool # 是否使用hybrid
    results: list[QuestionResult] # 结果

    @property
    def positive_results(self) -> list[QuestionResult]: # 正样本结果
        return [r for r in self.results if not r.negative]

    @property
    def recall_at_k(self) -> float: # 召回率
        positive = self.positive_results
        if not positive:
            return 0.0
        hits = sum(1 for r in positive if r.hit)
        return hits / len(positive)

    @property
    def hit_count(self) -> int: # 命中数量
        return sum(1 for r in self.positive_results if r.hit)

    @property
    def total_positive(self) -> int: # 正样本数量
        return len(self.positive_results)


def load_questions(path: Path) -> list[EvalEntry]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    entries: list[EvalEntry] = []
    for item in payload:
        entries.append(
            EvalEntry(
                question=item["question"],
                expected_sources=item.get("expected_sources", []),
                expected_answer_contains=item.get("expected_answer_contains"),
                negative=bool(item.get("negative", False)),
            )
        )
    return entries


def _sources_from_docs(docs: list[Document], k: int) -> list[str]: # 从文档中获取来源   
    return [doc.metadata.get("source", "unknown") for doc in docs[:k]]


def _check_recall(
    retrieved_sources: list[str],
    expected_sources: list[str],
) -> tuple[bool, str | None]:
    for expected in expected_sources:
        if expected in retrieved_sources:
            return True, expected
    return False, None


def evaluate_question(
    entry: EvalEntry,
    k: int,
    *,
    use_hybrid: bool | None,
    use_reranker: bool | None,
) -> QuestionResult:
# 检索文档
    docs = retrieve_documents(
        entry.question,
        k=k,
        use_hybrid=use_hybrid,
        use_reranker=use_reranker,
    )
    retrieved_sources = _sources_from_docs(docs, k)
# 负样本的召回情况
    if entry.negative:
        return QuestionResult(
            question=entry.question,
            expected_sources=entry.expected_sources,
            retrieved_sources=retrieved_sources,
            hit=len(retrieved_sources) == 0,
            hit_source=None,
            negative=True,
        )
# 正样本的召回情况
    hit, hit_source = _check_recall(retrieved_sources, entry.expected_sources)
    return QuestionResult(
        question=entry.question,
        expected_sources=entry.expected_sources,
        retrieved_sources=retrieved_sources,
        hit=hit,
        hit_source=hit_source,
        negative=False,
    )


def run_evaluation(
    entries: list[EvalEntry],
    k: int,
    *,
    label: str,
    use_hybrid: bool | None,
    use_reranker: bool | None,
    verbose: bool = False,
) -> EvalSummary:
    results: list[QuestionResult] = []
    total = len(entries)
    for i, entry in enumerate(entries, 1):
        if verbose:
            print(f"  [{i}/{total}] {entry.question[:40]}...", flush=True)
        results.append(
            evaluate_question(entry, k, use_hybrid=use_hybrid, use_reranker=use_reranker)
        )
    hybrid = USE_HYBRID if use_hybrid is None else use_hybrid
    reranker = USE_RERANKER if use_reranker is None else use_reranker
    return EvalSummary(
        label=label,
        k=k,
        use_reranker=reranker,
        use_hybrid=hybrid,
        results=results,
    )


def print_summary(summary: EvalSummary) -> None:
    print(f"\n{'=' * 60}")
    print(f"配置: {summary.label}")
    print(
        f"USE_RERANKER={summary.use_reranker}  "
        f"USE_HYBRID={summary.use_hybrid}  K={summary.k}"
    )
    print(f"{'=' * 60}")

    for i, result in enumerate(summary.results, 1):
        if result.negative:
            status = "✓ 未召回" if result.hit else "△ 仍召回了 chunk（可接受，供人工判断）"
            print(f"\n[{i}/{len(summary.results)}] {result.question}")
            print(f"  负样本 | {status} | 检索来源: {result.retrieved_sources}")
            continue

        status = f"✓ 命中 {result.hit_source}" if result.hit else "✗ 未命中"
        expected = ", ".join(result.expected_sources)
        retrieved = ", ".join(result.retrieved_sources) or "（无）"
        print(f"\n[{i}/{len(summary.results)}] {result.question}")
        print(f"  Recall@{summary.k}: {status}")
        print(f"  期望来源: {expected}")
        print(f"  实际来源: {retrieved}")

    print(f"\n--- 汇总 ---")
    print(
        f"Recall@{summary.k}: {summary.hit_count}/{summary.total_positive} "
        f"({summary.recall_at_k:.0%})"
    )
    negative = [r for r in summary.results if r.negative]
    if negative:
        passed = sum(1 for r in negative if r.hit)
        total_neg = len(negative)
        if passed == total_neg:
            print(f"负样本: {passed}/{total_neg} 通过（库外问题均未召回 chunk）")
        else:
            failed = total_neg - passed
            print(
                f"负样本: {passed}/{total_neg} 通过，{failed} 条库外问题仍误召回了 chunk"
            )


def print_compare_table(summaries: list[EvalSummary]) -> None:
    print(f"\n{'=' * 60}")
    print("A/B 对比")
    print(f"{'=' * 60}")
    print(f"{'配置':<22} {'Recall@K':>10} {'命中':>8}")
    print("-" * 42)
    for summary in summaries:
        hits = f"{summary.hit_count}/{summary.total_positive}"
        print(
            f"{summary.label:<22} {summary.recall_at_k:>9.0%} {hits:>8}"
        )


def prewarm_models(*, need_reranker: bool) -> None:
    """评估前预加载模型，避免首题加载时长时间无输出。"""
    from src.embeddings import get_embedding_model
    from src.reranker import get_reranker_model
    from src.vector_store import get_vectorstore

    print("预加载 Embedding 模型...", flush=True)
    get_embedding_model()
    get_vectorstore()
    if need_reranker:
        print("预加载 Reranker 模型（CPU 密集，首次约 1-3 分钟）...", flush=True)
        get_reranker_model()
        print("Reranker 就绪", flush=True)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="RAG 检索评估 — Recall@K")
    parser.add_argument(
        "--questions",
        type=Path,
        default=DEFAULT_QUESTIONS_PATH,
        help="评估集 JSON 路径",
    )
    parser.add_argument("--k", type=int, default=RETRIEVAL_K, help="Top-K")
    parser.add_argument(
        "--compare",
        action="store_true",
        help="对比 Naive / Reranker / Reranker+Hybrid 三种配置",
    )
    parser.add_argument(
        "--fast-compare",
        action="store_true",
        help="快速对比 Naive vs Hybrid（跳过 Reranker，CPU 友好）",
    )
    parser.add_argument("--reranker", action="store_true", help="启用 Reranker")
    parser.add_argument("--no-reranker", action="store_true", help="关闭 Reranker")
    parser.add_argument("--hybrid", action="store_true", help="启用混合检索")
    parser.add_argument("--no-hybrid", action="store_true", help="关闭混合检索")
    parser.add_argument(
        "--label",
        default="当前配置",
        help="单次运行时的配置标签",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if get_collection_count() == 0:
        print("向量库为空，请先运行: python steps/step3_ingest_docs.py")
        return 1

    if not args.questions.exists():
        print(f"评估集不存在: {args.questions}")
        return 1

    entries = load_questions(args.questions)
    if not entries:
        print("评估集为空")
        return 1

    reranker_set = args.reranker or args.no_reranker
    hybrid_set = args.hybrid or args.no_hybrid
    if reranker_set and args.reranker and args.no_reranker:
        print("不能同时指定 --reranker 与 --no-reranker")
        return 1
    if hybrid_set and args.hybrid and args.no_hybrid:
        print("不能同时指定 --hybrid 与 --no-hybrid")
        return 1

    use_reranker: bool | None = None
    use_hybrid: bool | None = None
    if args.reranker:
        use_reranker = True
    elif args.no_reranker:
        use_reranker = False
    if args.hybrid:
        use_hybrid = True
    elif args.no_hybrid:
        use_hybrid = False

    if args.compare or args.fast_compare:
        if args.fast_compare:
            configs = [
                ("Naive（纯向量）", False, False),
                ("Hybrid（BM25+向量）", False, True),
            ]
            print("快速对比模式：跳过 Reranker（CPU 友好）")
        else:
            configs = [
                ("Naive（纯向量）", False, False),
                ("Reranker", True, False),
                ("Reranker + Hybrid", True, True),
            ]
        need_reranker = any(r for _, r, _ in configs)
        prewarm_models(need_reranker=need_reranker)
        summaries: list[EvalSummary] = []
        hint = "" if args.fast_compare else "（Reranker 精排为 CPU 密集型，每题约数秒）"
        print(f"将依次评估 {len(configs)} 种配置 × {len(entries)} 题{hint}")
        for idx, (label, reranker, hybrid) in enumerate(configs, 1):
            if reranker:
                print(f"\n>>> 配置 {idx}/{len(configs)}: {label}（CPU 密集）", flush=True)
            else:
                print(f"\n>>> 配置 {idx}/{len(configs)}: {label}", flush=True)
            summaries.append(
                run_evaluation(
                    entries,
                    args.k,
                    label=label,
                    use_hybrid=hybrid,
                    use_reranker=reranker,
                    verbose=True,
                )
            )
        for summary in summaries:
            print_summary(summary)
        print_compare_table(summaries)
        return 0

    summary = run_evaluation(
        entries,
        args.k,
        label=args.label,
        use_hybrid=use_hybrid,
        use_reranker=use_reranker,
    )
    print_summary(summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())

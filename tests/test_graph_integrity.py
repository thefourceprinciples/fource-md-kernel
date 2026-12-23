import unittest

from fource_md.graph import CUCVerificationGraph
from fource_md.ledger import DeltaFragment


def fragment(node_id):
    return DeltaFragment(
        delta_id=node_id,
        doc_id=node_id,
        inputs={},
        outputs={},
        C_K=1.0,
        C_T=1.0,
    )


class TestCUCVerificationGraphIntegrity(unittest.TestCase):
    def test_valid_graph_executes_in_dependency_order(self):
        calls = []
        graph = CUCVerificationGraph()
        graph.register("root", [], lambda _cache: calls.append("root") or fragment("root"))
        graph.register("child", ["root"], lambda _cache: calls.append("child") or fragment("child"))

        result = graph.run()

        self.assertEqual(calls, ["root", "child"])
        self.assertEqual(result["child"].upstream_hashes, [result["root"].state_hash])

    def test_self_cycle_rejected_before_any_executor_runs(self):
        calls = []
        graph = CUCVerificationGraph()
        graph.register("self", ["self"], lambda _cache: calls.append("self") or fragment("self"))

        with self.assertRaisesRegex(ValueError, "DAG_CYCLE_DETECTED"):
            graph.run()
        self.assertEqual(calls, [])

    def test_multi_node_cycle_rejected_before_any_executor_runs(self):
        calls = []
        graph = CUCVerificationGraph()
        graph.register("a", ["b"], lambda _cache: calls.append("a") or fragment("a"))
        graph.register("b", ["c"], lambda _cache: calls.append("b") or fragment("b"))
        graph.register("c", ["a"], lambda _cache: calls.append("c") or fragment("c"))

        with self.assertRaisesRegex(ValueError, "DAG_CYCLE_DETECTED"):
            graph.run()
        self.assertEqual(calls, [])

    def test_missing_dependency_rejected_before_execution(self):
        calls = []
        graph = CUCVerificationGraph()
        graph.register("dependent", ["missing"], lambda _cache: calls.append(True) or fragment("dependent"))

        with self.assertRaisesRegex(ValueError, "DAG_MISSING_DEPENDENCY"):
            graph.run()
        self.assertEqual(calls, [])

    def test_duplicate_node_registration_rejected(self):
        graph = CUCVerificationGraph()
        graph.register("node", [], lambda _cache: fragment("node"))
        with self.assertRaisesRegex(ValueError, "DAG_DUPLICATE_NODE_ID"):
            graph.register("node", [], lambda _cache: fragment("replacement"))

    def test_duplicate_dependency_registration_rejected(self):
        graph = CUCVerificationGraph()
        with self.assertRaisesRegex(ValueError, "DAG_DUPLICATE_DEPENDENCY"):
            graph.register("node", ["upstream", "upstream"], lambda _cache: fragment("node"))

    def test_invalidation_is_cycle_safe_and_transitive(self):
        graph = CUCVerificationGraph()
        graph.register("a", [], lambda _cache: fragment("a"))
        graph.register("b", ["a"], lambda _cache: fragment("b"))
        graph.register("c", ["b"], lambda _cache: fragment("c"))
        graph.run()
        graph.deps["a"] = ["c"]  # Simulate corrupted in-memory dependency metadata.
        graph.invalidate("a")
        self.assertTrue({"a", "b", "c"}.issubset(graph.stale))


if __name__ == "__main__":
    unittest.main()

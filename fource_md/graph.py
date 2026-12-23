from typing import Callable, Dict, List, Tuple
from .algebra import UnifiedCoherenceScore, select_min_distortion_branch
from .ledger import DeltaFragment


class CUCVerificationGraph:
    """Directed acyclic graph with whole-graph validation before execution."""

    def __init__(self):
        self.nodes: Dict[str, Callable[[Dict[str, DeltaFragment]], DeltaFragment]] = {}
        self.deps: Dict[str, List[str]] = {}
        self.cache: Dict[str, DeltaFragment] = {}
        self.stale: set[str] = set()

    def register(
        self,
        delta_id: str,
        upstream: List[str],
        fn: Callable[[Dict[str, DeltaFragment]], DeltaFragment],
    ) -> None:
        if not isinstance(delta_id, str) or not delta_id.strip():
            raise ValueError("DAG_INVALID_NODE_ID: node IDs must be non-empty strings")
        if delta_id in self.nodes:
            raise ValueError(f"DAG_DUPLICATE_NODE_ID: {delta_id}")
        if not isinstance(upstream, list) or any(
            not isinstance(item, str) or not item.strip() for item in upstream
        ):
            raise ValueError("DAG_INVALID_DEPENDENCY_ID: dependencies must be non-empty strings")
        if len(set(upstream)) != len(upstream):
            raise ValueError(f"DAG_DUPLICATE_DEPENDENCY: {delta_id}")
        if not callable(fn):
            raise TypeError(f"DAG_INVALID_EXECUTOR: {delta_id}")
        self.nodes[delta_id] = fn
        self.deps[delta_id] = list(upstream)
        self.stale.add(delta_id)

    def invalidate(self, delta_id: str) -> None:
        """Invalidate a node and all descendants without recursive traversal."""
        if delta_id not in self.nodes:
            raise KeyError(f"DAG_UNKNOWN_NODE: {delta_id}")

        reverse_edges: Dict[str, List[str]] = {node: [] for node in self.nodes}
        for node_id, upstreams in self.deps.items():
            for upstream_id in upstreams:
                reverse_edges.setdefault(upstream_id, []).append(node_id)

        pending = [delta_id]
        visited: set[str] = set()
        while pending:
            current = pending.pop()
            if current in visited:
                continue
            visited.add(current)
            if current in self.nodes:
                self.stale.add(current)
            pending.extend(
                sorted(reverse_edges.get(current, []), reverse=True)
            )

    def _topo_order(self) -> List[str]:
        """Validate IDs, missing dependencies, and cycles before returning an order."""
        for node_id, upstreams in self.deps.items():
            if node_id not in self.nodes:
                raise ValueError(f"DAG_UNKNOWN_NODE: {node_id}")
            for upstream_id in upstreams:
                if upstream_id not in self.nodes:
                    raise ValueError(
                        f"DAG_MISSING_DEPENDENCY: {node_id} requires {upstream_id}"
                    )

        # 0 = unseen, 1 = currently visiting, 2 = fully processed.
        state: Dict[str, int] = {}
        order: List[str] = []
        stack: List[str] = []

        def visit(node_id: str) -> None:
            status = state.get(node_id, 0)
            if status == 2:
                return
            if status == 1:
                try:
                    start = stack.index(node_id)
                    cycle = stack[start:] + [node_id]
                except ValueError:
                    cycle = [node_id, node_id]
                raise ValueError("DAG_CYCLE_DETECTED: " + " -> ".join(cycle))

            state[node_id] = 1
            stack.append(node_id)
            for upstream_id in self.deps.get(node_id, []):
                visit(upstream_id)
            stack.pop()
            state[node_id] = 2
            order.append(node_id)

        for node_id in self.nodes:
            visit(node_id)
        return order

    def run(self) -> Dict[str, DeltaFragment]:
        # The entire graph is checked before the first executor is invoked.
        for node_id in self._topo_order():
            upstreams = self.deps.get(node_id, [])
            cached = self.cache.get(node_id)
            upstream_changed = cached is None or any(
                u in self.stale or self.cache[u].state_hash not in cached.upstream_hashes
                for u in upstreams
            )
            if node_id in self.stale or upstream_changed:
                frag = self.nodes[node_id](self.cache)
                frag.upstream_hashes = [self.cache[u].state_hash for u in upstreams]
                self.cache[node_id] = frag
                self.stale.discard(node_id)
        return self.cache

    def chain_distortion(self) -> float:
        """CS semiring chain cost: E_chain = sum(E_total) across all executed nodes."""
        results = self.run()
        return round(sum(frag.E_total for frag in results.values()), 6)


def evaluate_hypothesis_branches(
    branch_graphs: Dict[str, CUCVerificationGraph]
) -> Tuple[str, float, Dict[str, Dict[str, DeltaFragment]]]:
    """Run multiple non-contradictory hypothesis DAGs and select min-distortion winner k*."""
    executed: Dict[str, Dict[str, DeltaFragment]] = {}
    branch_scores: Dict[str, UnifiedCoherenceScore] = {}

    for name, graph in branch_graphs.items():
        res = graph.run()
        executed[name] = res
        total_e = sum(f.E_total for f in res.values())
        avg_e = total_e / max(len(res), 1)
        branch_scores[name] = UnifiedCoherenceScore(
            C_K=pow(2.718281828, -avg_e),
            C_T=1.0,
            C_phi_group=1.0,
            ctr_density=0.0,
        )

    winner, win_score = select_min_distortion_branch(branch_scores)
    return winner, win_score.E_total, executed

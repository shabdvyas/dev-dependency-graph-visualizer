# Dependency Graph Visualizer
# Cycles, topological order, hubs, orphans and an ASCII tree.
from collections import defaultdict, deque

class DependencyGraph:
    def __init__(self):
        self.edges = defaultdict(set)   # module -> modules it depends on
        self.nodes = set()

    def add(self, module, dependencies=()):
        self.nodes.add(module)
        for dep in dependencies:
            self.nodes.add(dep)
            self.edges[module].add(dep)

    def dependents(self):
        reverse = defaultdict(set)
        for module, deps in self.edges.items():
            for dep in deps:
                reverse[dep].add(module)
        return reverse

    def find_cycles(self):
        cycles, state, stack = [], {}, []
        def visit(node):
            state[node] = "visiting"
            stack.append(node)
            for dep in sorted(self.edges.get(node, ())):
                if state.get(dep) == "visiting":
                    start = stack.index(dep)
                    cycles.append(stack[start:] + [dep])
                elif dep not in state:
                    visit(dep)
            stack.pop()
            state[node] = "done"
        for node in sorted(self.nodes):
            if node not in state:
                visit(node)
        return cycles

    def topological_order(self):
        # Kahn's algorithm: dependencies before dependents.
        indegree = {n: 0 for n in self.nodes}
        reverse = self.dependents()
        for module, deps in self.edges.items():
            indegree[module] = len(deps)
        queue = deque(sorted(n for n, d in indegree.items() if d == 0))
        order = []
        while queue:
            node = queue.popleft()
            order.append(node)
            for dependent in sorted(reverse.get(node, ())):
                indegree[dependent] -= 1
                if indegree[dependent] == 0:
                    queue.append(dependent)
        return order if len(order) == len(self.nodes) else []

    def hubs(self, top=3):
        reverse = self.dependents()
        ranked = sorted(self.nodes,
                        key=lambda n: len(reverse.get(n, ())), reverse=True)
        return [(n, len(reverse.get(n, ()))) for n in ranked[:top]]

    def orphans(self):
        reverse = self.dependents()
        return sorted(n for n in self.nodes
                      if not self.edges.get(n) and not reverse.get(n))

    def render_tree(self, root, prefix="", seen=None):
        seen = seen or set()
        lines = [prefix + root]
        deps = sorted(self.edges.get(root, ()))
        for i, dep in enumerate(deps):
            last = i == len(deps) - 1
            branch = "└── " if last else "├── "
            child_prefix = prefix + ("    " if last else "│   ")
            if dep in seen:
                lines.append(prefix + branch + dep + " (seen)")
            else:
                sub = self.render_tree(dep, "", seen | {root})
                lines.append(prefix + branch + sub[0])
                lines.extend(child_prefix + line for line in sub[1:])
        return lines

def build_sample():
    graph = DependencyGraph()
    graph.add("app", ["router", "auth", "config"])
    graph.add("router", ["handlers", "config"])
    graph.add("handlers", ["db", "templates", "auth"])
    graph.add("auth", ["db", "crypto"])
    graph.add("db", ["config"])
    graph.add("templates", ["config"])
    graph.add("crypto", [])
    graph.add("config", [])
    graph.add("legacy_report", [])
    return graph

def main():
    graph = build_sample()
    print("\n".join(graph.render_tree("app")))
    print("\nBuild order:", " -> ".join(graph.topological_order()))
    print("Cycles:", graph.find_cycles() or "none")
    print("Hubs (most depended on):", graph.hubs())
    print("Orphans:", graph.orphans())
    cyclic = DependencyGraph()
    cyclic.add("a", ["b"]); cyclic.add("b", ["c"]); cyclic.add("c", ["a"])
    print("Cyclic demo:", cyclic.find_cycles())

if __name__ == "__main__":
    main()

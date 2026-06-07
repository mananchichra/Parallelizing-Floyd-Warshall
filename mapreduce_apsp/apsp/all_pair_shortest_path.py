from dataclasses import dataclass
from typing import Dict, List, Tuple, Set
import copy
from mapreduce.simple_mapreduce import SimpleMapReduce

@dataclass
class Node:
    node_id: int
    adjacency_list: Dict[int, int]
    
    @classmethod
    def from_string(cls, line: str) -> 'Node':
        parts = line.strip().split(None, 1)
        node_id = int(parts[0])
        adjacency_list = {}
        
        if len(parts) > 1 and parts[1].strip():
            edges = parts[1].split('|')
            for edge in edges:
                if edge:
                    dest, weight = map(int, edge.split(','))
                    adjacency_list[dest] = weight
                    
        return cls(node_id, adjacency_list)
    
    def __str__(self) -> str:
        edges = []
        for dest, weight in sorted(self.adjacency_list.items()):
            edges.append(f"{dest},{weight}")
        return f"{self.node_id} {('|'.join(edges))}"

class AllPairShortestPath:
    def __init__(self, graph_data: str):
        self.nodes = {}
        for line in graph_data.strip().split('\n'):
            if line.strip():
                node = Node.from_string(line)
                self.nodes[node.node_id] = node
        
    def mapper(self, key: int, value: str) -> List[Tuple[int, str]]:
        current_node = Node.from_string(value)
        results = [(current_node.node_id, f"ORIGINAL|{value}")]
        
        for i in self.nodes.values():
            if current_node.node_id in i.adjacency_list:
                dist_ik = i.adjacency_list[current_node.node_id]
                
                for j, dist_kj in current_node.adjacency_list.items():
                    if j != i.node_id: 
                        new_dist = dist_ik + dist_kj
                        results.append((i.node_id, f"PATH|{j},{new_dist}"))
                        
        return results
    
    def reducer(self, key: int, values: List[str]) -> List[Tuple[int, str]]:
        shortest_paths = {}
        updated = False
        
        for value in values:
            type_tag, data = value.split('|', 1)
            
            if type_tag == "ORIGINAL":
                node = Node.from_string(data)
                shortest_paths.update(node.adjacency_list)
            else:  
                dest, new_dist = map(int, data.split(','))
                new_dist = int(new_dist)
                
                if dest not in shortest_paths or new_dist < shortest_paths[dest]:
                    shortest_paths[dest] = new_dist
                    updated = True
        
        output_edges = []
        for dest, dist in sorted(shortest_paths.items()):
            output_edges.append(f"{dest},{dist}")
        output = f"{key} {('|'.join(output_edges))}"
        
        return [(key, output)]
    
    def run(self, max_iterations: int = 10) -> Tuple[Dict[int, List[str]], int]:
        mapreduce = SimpleMapReduce(self.mapper, self.reducer)
        iteration = 0
        current_graph = [(node.node_id, str(node)) for node in self.nodes.values()]
        prev_graph = None
        
        while iteration < max_iterations:
            result = mapreduce(current_graph)
            new_graph = [(k, v[0]) for k, vs in result.items() for v in [vs]]
            
            if prev_graph == new_graph:
                break
                
            prev_graph = new_graph
            current_graph = new_graph
            iteration += 1
            
        return result, iteration

def main():
    sample_graph = """
    1 2,5|3,4
    2 3,3|4,2
    3 4,2|1,8
    4 1,7|2,1
    """
    
    apsp = AllPairShortestPath(sample_graph)
    final_result, iterations = apsp.run()
    
    print(f"\nConverged after {iterations} iterations.")
    print("\nFinal shortest paths:")
    for node_id, paths in final_result.items():
        print(paths[0])

if __name__ == "__main__":
    main()
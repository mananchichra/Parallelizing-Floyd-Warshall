from apsp.all_pair_shortest_path import AllPairShortestPath
import os

def read_graph_file(filepath):
    with open(filepath, 'r') as f:
        return f.read()

def save_results(results, output_path):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w') as f:
        for node_id, paths in results.items():
            f.write(f"{paths[0]}\n")

def main():
    # Read input graph
    input_path = os.path.join('data', 'sample_graph.txt')
    graph_data = read_graph_file(input_path)
    
    # Run APSP
    apsp = AllPairShortestPath(graph_data)
    final_result, iterations = apsp.run()
    
    # Save results
    output_path = os.path.join('data', 'shortest_paths.txt')
    save_results(final_result, output_path)
    
    print(f"\nConverged after {iterations} iterations.")
    print(f"Results saved to {output_path}")
    print("\nFinal shortest paths:")
    for node_id, paths in final_result.items():
        print(paths[0])

if __name__ == "__main__":
    main()
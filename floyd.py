import sys
import math
import time
from collections import defaultdict

def parse_graph_from_file(filename):
    """Parse the adjacency list from the file."""
    graph = defaultdict(list)
    nodes = set()
    
    with open(filename, 'r') as file:
        for line in file:
            node, edges = line.split(' ', 1)
            node = int(node)
            nodes.add(node)
            edges = edges.strip().strip('|')
            
            if edges:
                for edge in edges.split('|'):
                    neighbor, weight = map(int, edge.split(','))
                    graph[node].append((neighbor, weight))
                    nodes.add(neighbor)
                    
    return graph, nodes

def floyd_warshall(graph, nodes):
    """Floyd-Warshall algorithm to find shortest paths between all pairs of nodes."""
    dist = {node: {other: math.inf for other in nodes} for node in nodes}
    
    # Set the distance from a node to itself as 0
    for node in nodes:
        dist[node][node] = 0  
    
    # Initialize distances with direct edges from the graph
    for u in graph:
        for v, weight in graph[u]:
            dist[u][v] = weight
    
    start_time = time.time()
    
    # Run the Floyd-Warshall algorithm
    for k in nodes:
        for i in nodes:
            for j in nodes:
                if dist[i][j] > dist[i][k] + dist[k][j]:
                    dist[i][j] = dist[i][k] + dist[k][j]
                    
    elapsed_time = time.time() - start_time
    return dist, elapsed_time

def format_output(dist):
    """Format the shortest path distances in the specified output format."""
    nodes = sorted(dist.keys())
    output = []
    
    for i in nodes:
        line = f"{i}"
        edges = [
            f"{j},{int(dist[i][j])}" for j in nodes 
            if i != j and dist[i][j] < math.inf
        ]
        
        if edges:
            line += " " + "|".join(edges)
            
        output.append(line)
    
    return "\n".join(output)

def main():
    """Main function to handle input, process the graph, and save the output."""
    num_nodes = int(sys.argv[1])
    num_edges = int(sys.argv[2])
    
    file_name = f'graph_{num_nodes}_{num_edges}.txt'
    graph, nodes = parse_graph_from_file(f'graphs/{file_name}')
    
    distances, time_taken = floyd_warshall(graph, nodes)
    
    formatted_output = format_output(distances)
    
    print(f'Time taken: {time_taken:.4f} seconds')
    
    output_file_path = f"floydout/{file_name}"
    with open(output_file_path, 'w') as file:
        file.write(f"{time_taken:.4f}\n")
        file.write(formatted_output)

if __name__ == "__main__":
    main()

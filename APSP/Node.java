import java.util.*;

public class Node {
    int nodeId;
    Map<Integer, Integer> adjacencyList;
    
    public Node() {
        this.adjacencyList = new HashMap<>();
    }
    
    public Node(String line) {
        this();
        String[] parts = line.trim().split("\\s+", 2);
        this.nodeId = Integer.parseInt(parts[0]);
        
        if (parts.length > 1 && !parts[1].trim().isEmpty()) {
            String[] edges = parts[1].split("\\|");
            for (String edge : edges) {
                if (!edge.isEmpty()) {
                    String[] edgeParts = edge.split(",");
                    if (edgeParts.length == 2) {
                        int destNode = Integer.parseInt(edgeParts[0].trim());
                        int weight = Integer.parseInt(edgeParts[1].trim());
                        adjacencyList.put(destNode, weight);
                    }
                }
            }
        }
    }
    
    @Override
    public String toString() {
        StringBuilder sb = new StringBuilder();
        sb.append(nodeId).append(" ");
        List<Map.Entry<Integer, Integer>> sortedEdges = 
            new ArrayList<>(adjacencyList.entrySet());
        Collections.sort(sortedEdges, Map.Entry.comparingByKey());
        
        boolean first = true;
        for (Map.Entry<Integer, Integer> edge : sortedEdges) {
            if (!first) {
                sb.append("|");
            }
            sb.append(edge.getKey()).append(",")
              .append(edge.getValue());
            first = false;
        }
        return sb.toString();
    }

    // Getters and additional methods
    public int getNodeId() {
        return nodeId;
    }

    public Map<Integer, Integer> getAdjacencyList() {
        return adjacencyList;
    }
}
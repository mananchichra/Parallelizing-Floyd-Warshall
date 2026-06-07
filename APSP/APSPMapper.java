import java.io.IOException;
import java.util.*;

import org.apache.hadoop.mapreduce.Mapper;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.io.Object;

public class APSPMapper extends Mapper<Object, Text, Text, Text> {
    private List<Node> allNodes;
    
    @Override
    protected void setup(Context context) throws IOException {
        allNodes = new ArrayList<>();
        String[] inputLines = context.getConfiguration().get("input.graph").split("\n");
        for (String line : inputLines) {
            if (!line.trim().isEmpty()) {
                allNodes.add(new Node(line));
            }
        }
    }
    
    @Override
    public void map(Object key, Text value, Context context) 
            throws IOException, InterruptedException {
        // Parse current node k
        Node k = new Node(value.toString());
        
        // Emit original node
        context.write(new Text(String.valueOf(k.getNodeId())), 
                     new Text("ORIGINAL|" + value.toString()));
        
        // For each node i that has an edge to k
        for (Node i : allNodes) {
            if (i.getAdjacencyList().containsKey(k.getNodeId())) {
                int distIK = i.getAdjacencyList().get(k.getNodeId());
                
                // For each node j that k has an edge to
                for (Map.Entry<Integer, Integer> edgeKJ : k.getAdjacencyList().entrySet()) {
                    int j = edgeKJ.getKey();
                    int distKJ = edgeKJ.getValue();
                    
                    if (j != i.getNodeId()) {  // Avoid self-loops
                        // Calculate new distance i->j through k
                        int newDist = distIK + distKJ;

                        context.write(new Text(String.valueOf(i.getNodeId())), 
                                    new Text("PATH|" + j + "," + newDist));
                    }
                }
            }
        }
    }
}
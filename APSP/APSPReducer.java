import java.io.IOException;
import java.util.*;

import org.apache.hadoop.mapreduce.Reducer;
import org.apache.hadoop.io.Text;

public class APSPReducer extends Reducer<Text, Text, Text, Text> {
    @Override
    public void reduce(Text key, Iterable<Text> values, Context context) 
            throws IOException, InterruptedException {
        Map<Integer, Integer> shortestPaths = new HashMap<>();
        boolean updatedPaths = false;
        
        // Process all values
        for (Text value : values) {
            String line = value.toString();
            String[] parts = line.split("\\|", 2);
            String type = parts[0];
            String data = parts[1];
            
            if (type.equals("ORIGINAL")) {
                Node node = new Node(data);
                shortestPaths.putAll(node.getAdjacencyList());
            } else if (type.equals("PATH")) {
                String[] pathParts = data.split(",");
                int dest = Integer.parseInt(pathParts[0]);
                int newDist = Integer.parseInt(pathParts[1]);
                
                // Update if this is a shorter path
                if (!shortestPaths.containsKey(dest) || 
                    newDist < shortestPaths.get(dest)) {
                    shortestPaths.put(dest, newDist);
                    updatedPaths = true;
                }
            }
        }
        
        // Build output string
        StringBuilder output = new StringBuilder();
        List<Map.Entry<Integer, Integer>> sortedPaths = 
            new ArrayList<>(shortestPaths.entrySet());
        Collections.sort(sortedPaths, Map.Entry.comparingByKey());
        
        boolean first = true;
        for (Map.Entry<Integer, Integer> path : sortedPaths) {
            if (!first) {
                output.append("|");
            }
            output.append(path.getKey()).append(",").append(path.getValue());
            first = false;
        }
        
        context.write(key, new Text(output.toString()));
        
        if (updatedPaths) {
            context.getCounter("APSP", "UPDATES").increment(1);
        }
    }
}
import java.io.IOException;

import org.apache.hadoop.conf.Configuration;
import org.apache.hadoop.fs.FileSystem;
import org.apache.hadoop.fs.Path;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.mapreduce.Job;
import org.apache.hadoop.mapreduce.lib.input.FileInputFormat;
import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;
import org.apache.hadoop.mapreduce.Counter;

public class AllPairShortestPath {
    public static void main(String[] args) throws Exception {
        if (args.length != 2) {
            System.err.println("Usage: AllPairShortestPath <input path> <output path>");
            System.exit(-1);
        }
        
        Configuration conf = new Configuration();
        FileSystem fs = FileSystem.get(conf);
        Path outputBasePath = new Path(args[1]);
        
        // Read and store the input graph
        StringBuilder inputGraph = new StringBuilder();
        try (java.io.BufferedReader reader = new java.io.BufferedReader(
                new java.io.InputStreamReader(fs.open(new Path(args[0]))))) {
            String line;
            while ((line = reader.readLine()) != null) {
                inputGraph.append(line).append("\n");
            }
        }
        
        String inputPath = args[0];
        int iteration = 0;
        long updates;
        
        do {
            conf = new Configuration();
            conf.set("input.graph", inputGraph.toString());
            
            Path iterOutputPath = new Path(outputBasePath, "iteration_" + iteration);
            
            // Delete output path if it exists
            if (fs.exists(iterOutputPath)) {
                fs.delete(iterOutputPath, true);
            }
            
            Job job = Job.getInstance(conf, "APSP Iteration " + iteration);
            job.setJarByClass(AllPairShortestPath.class);
            
            job.setMapperClass(APSPMapper.class);
            job.setReducerClass(APSPReducer.class);
            
            job.setOutputKeyClass(Text.class);
            job.setOutputValueClass(Text.class);
            
            FileInputFormat.addInputPath(job, new Path(inputPath));
            FileOutputFormat.setOutputPath(job, iterOutputPath);
            
            job.waitForCompletion(true);
            
            Counter updatesCounter = job.getCounters().findCounter("APSP", "UPDATES");
            updates = updatesCounter.getValue();
            
            // Update input path for next iteration
            Path nextInputPath = new Path(iterOutputPath, "part-r-00000");
            if (!fs.exists(nextInputPath)) {
                throw new IOException("Output file not found: " + nextInputPath);
            }
            
            inputPath = nextInputPath.toString();
            
            // Read and update input graph for next iteration
            inputGraph = new StringBuilder();
            try (java.io.BufferedReader reader = new java.io.BufferedReader(
                    new java.io.InputStreamReader(fs.open(nextInputPath)))) {
                String line;
                while ((line = reader.readLine()) != null) {
                    inputGraph.append(line).append("\n");
                }
            }
            
            iteration++;
            
        } while (updates > 0 && iteration < 1);
    }
}
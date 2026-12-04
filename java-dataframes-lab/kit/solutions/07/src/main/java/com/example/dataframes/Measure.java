package com.example.dataframes;

public class Measure {
    public static void report(String label, long start) {
        long ms = (System.nanoTime() - start) / 1_000_000;
        Runtime runtime = Runtime.getRuntime();
        System.gc();
        long usedMb = (runtime.totalMemory() - runtime.freeMemory()) / 1_000_000;
        System.out.println(label + " : " + ms + " ms, " + usedMb + " Mo de tas occupés");
    }
}

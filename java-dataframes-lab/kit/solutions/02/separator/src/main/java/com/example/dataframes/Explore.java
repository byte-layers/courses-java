package com.example.dataframes;

import tech.tablesaw.api.Table;
import tech.tablesaw.io.csv.CsvReadOptions;

public class Explore {
    public static void main(String[] args) {
        CsvReadOptions options = CsvReadOptions.builder("data/dpt2022.csv")
                .separator(';')
                .build();
        Table names = Table.read().csv(options);
        System.out.println(names.shape());
        System.out.println(names.structure());
        System.out.println(names.first(3));
    }
}

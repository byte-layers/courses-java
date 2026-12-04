package com.example.dataframes;

import java.util.Map;
import tech.tablesaw.api.ColumnType;
import tech.tablesaw.api.Table;
import tech.tablesaw.io.csv.CsvReadOptions;

public class BirthNames {
    public static Table load() {
        CsvReadOptions options = CsvReadOptions.builder("data/dpt2022.csv")
                .separator(';')
                .missingValueIndicator("XXXX", "XX")
                .columnTypesPartial(Map.of("dpt", ColumnType.STRING))
                .build();
        return Table.read().csv(options);
    }
}

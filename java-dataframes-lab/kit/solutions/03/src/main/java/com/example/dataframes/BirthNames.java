package com.example.dataframes;

import java.io.File;
import java.nio.charset.StandardCharsets;
import java.util.Map;
import tech.tablesaw.api.ColumnType;
import tech.tablesaw.api.Table;
import tech.tablesaw.io.Source;
import tech.tablesaw.io.csv.CsvReadOptions;

public class BirthNames {
    public static Table load() {
        Source source = new Source(new File("data/dpt2022.csv"), StandardCharsets.UTF_8);
        CsvReadOptions options = CsvReadOptions.builder(source)
                .separator(';')
                .missingValueIndicator("XXXX", "XX")
                .columnTypesPartial(Map.of("dpt", ColumnType.STRING))
                .build();
        return Table.read().csv(options);
    }
}

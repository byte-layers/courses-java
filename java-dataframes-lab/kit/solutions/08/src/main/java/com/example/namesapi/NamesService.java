package com.example.namesapi;

import static tech.tablesaw.aggregate.AggregateFunctions.sum;

import java.io.File;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.Map;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import tech.tablesaw.api.ColumnType;
import tech.tablesaw.api.Table;
import tech.tablesaw.io.Source;
import tech.tablesaw.io.csv.CsvReadOptions;

@Service
public class NamesService {

    private final Table names;

    public NamesService(@Value("${names.file}") String file) {
        CsvReadOptions options = CsvReadOptions
                .builder(new Source(new File(file), StandardCharsets.UTF_8))
                .separator(';')
                .missingValueIndicator("XXXX", "XX")
                .columnTypesPartial(Map.of("dpt", ColumnType.STRING))
                .build();
        Table all = Table.read().csv(options);
        names = all.dropWhere(all.stringColumn("preusuel").isEqualTo("_PRENOMS_RARES"))
                .dropRowsWithMissingValues();
        names.addColumns(names.intColumn("annais").map(y -> y / 10 * 10).setName("decennie"));
    }

    public List<DecadeCount> decades(String name) {
        Table one = names.where(names.stringColumn("preusuel").isEqualTo(name.toUpperCase()));
        Table byDecade = one.summarize("nombre", sum).by("decennie").sortOn("decennie");
        return byDecade.stream()
                .map(row -> new DecadeCount(row.getInt("decennie"), (long) row.getDouble("Sum [nombre]")))
                .toList();
    }

    public List<NameCount> top(int year) {
        Table oneYear = names.where(names.intColumn("annais").isEqualTo(year));
        Table byName = oneYear.summarize("nombre", sum).by("preusuel", "sexe")
                .sortDescendingOn("Sum [nombre]").first(10);
        return byName.stream()
                .map(row -> new NameCount(row.getString("preusuel"), row.getInt("sexe"),
                        (long) row.getDouble("Sum [nombre]")))
                .toList();
    }
}

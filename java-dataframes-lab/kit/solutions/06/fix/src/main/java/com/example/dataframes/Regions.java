package com.example.dataframes;

import static tech.tablesaw.aggregate.AggregateFunctions.sum;

import java.io.File;
import java.nio.charset.StandardCharsets;
import java.util.Map;
import tech.tablesaw.api.ColumnType;
import tech.tablesaw.api.Row;
import tech.tablesaw.api.Table;
import tech.tablesaw.io.Source;
import tech.tablesaw.io.csv.CsvReadOptions;
import tech.tablesaw.joining.JoinType;

public class Regions {
    public static void main(String[] args) {
        Table names = BirthNames.load();
        Table births = names.where(names.intColumn("annais").isEqualTo(2022))
                .summarize("nombre", sum).by("dpt");
        births.column("Sum [nombre]").setName("naissances");

        Source source = new Source(new File("data/v_departement_2026.csv"), StandardCharsets.UTF_8);
        Table departments = Table.read().csv(CsvReadOptions.builder(source)
                .columnTypesPartial(Map.of("DEP", ColumnType.STRING, "REG", ColumnType.STRING)));
        Row corsica = departments.appendRow();
        corsica.setString("DEP", "20");
        corsica.setString("REG", "94");
        corsica.setString("LIBELLE", "Corse");

        Table joined = births.joinOn("dpt").with(departments).rightJoinColumns("DEP")
                .type(JoinType.LEFT_OUTER).join();
        System.out.println(joined.shape());
        System.out.println(joined.where(joined.stringColumn("REG").isMissing()));
    }
}

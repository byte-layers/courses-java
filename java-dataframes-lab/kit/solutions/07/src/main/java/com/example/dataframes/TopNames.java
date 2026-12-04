package com.example.dataframes;

import static tech.tablesaw.aggregate.AggregateFunctions.sum;

import tech.tablesaw.api.Table;

public class TopNames {
    public static void main(String[] args) {
        long start = System.nanoTime();
        Table names = BirthNames.load();
        Table real = names.dropWhere(names.stringColumn("preusuel").isEqualTo("_PRENOMS_RARES"));
        Table totals = real.summarize("nombre", sum).by("preusuel", "sexe");
        System.out.println(totals.sortDescendingOn("Sum [nombre]").first(10));
        Measure.report("Tablesaw, " + names.rowCount() + " lignes en mémoire", start);
    }
}

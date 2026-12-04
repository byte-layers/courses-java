package com.example.dataframes;

import tech.tablesaw.api.IntColumn;
import tech.tablesaw.api.Table;

public class Decades {
    public static void main(String[] args) {
        Table names = BirthNames.load();
        IntColumn decade = names.intColumn("annais").map(year -> year / 10 * 10).setName("decennie");
        names.addColumns(decade);
        System.out.println(names.missingValueCounts());

        Table complete = names.dropRowsWithMissingValues();
        System.out.println("Lignes : " + names.rowCount() + ", complètes : " + complete.rowCount());
        System.out.println("Naissances, toutes les lignes : " + (long) names.intColumn("nombre").sum());
        System.out.println("Naissances, lignes complètes : " + (long) complete.intColumn("nombre").sum());
    }
}

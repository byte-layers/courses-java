package com.example.dataframes;

import tech.tablesaw.api.Table;

public class Top {
    public static void main(String[] args) {
        Table names = BirthNames.load();
        Table top = names
                .where(names.intColumn("annais").isEqualTo(2022)
                        .and(names.stringColumn("dpt").isEqualTo("31"))
                        .and(names.stringColumn("preusuel").isNotEqualTo("_PRENOMS_RARES")))
                .sortDescendingOn("nombre")
                .selectColumns("preusuel", "sexe", "nombre")
                .first(10);
        System.out.println(top);
    }
}

package com.example.dataframes;

import tech.tablesaw.api.IntColumn;
import tech.tablesaw.api.Table;

public class Decades {
    public static void main(String[] args) {
        Table names = BirthNames.load();
        IntColumn decade = names.intColumn("annais").map(year -> year / 10 * 10).setName("decennie");
        names.addColumns(decade);
        System.out.println(names.first(3));
        System.out.println(names.last(3));
    }
}

package com.example.dataframes;

import tech.tablesaw.api.Table;

public class Explore {
    public static void main(String[] args) {
        Table names = BirthNames.load();
        System.out.println(names.structure());
        System.out.println(names.first(3));
        System.out.println(names.last(3));
    }
}

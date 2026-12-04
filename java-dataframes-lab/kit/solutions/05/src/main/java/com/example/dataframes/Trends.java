package com.example.dataframes;

import static tech.tablesaw.aggregate.AggregateFunctions.sum;

import tech.tablesaw.api.Table;

public class Trends {
    public static void main(String[] args) {
        Table names = BirthNames.load().dropRowsWithMissingValues();
        names.addColumns(names.intColumn("annais").map(year -> year / 10 * 10).setName("decennie"));
        Table four = names.where(names.stringColumn("preusuel").isIn("MARIE", "JEAN", "EMMA", "KEVIN"));
        System.out.println(four.pivot("preusuel", "decennie", "nombre", sum));
    }
}

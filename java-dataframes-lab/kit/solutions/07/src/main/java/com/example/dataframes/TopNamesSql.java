package com.example.dataframes;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import tech.tablesaw.api.Table;

public class TopNamesSql {
    public static void main(String[] args) throws SQLException {
        long start = System.nanoTime();
        String sql = """
                select preusuel, sexe, sum(nombre)::bigint as total
                from read_csv('data/dpt2022.csv', nullstr = ['XXXX', 'XX'])
                where preusuel <> '_PRENOMS_RARES'
                group by preusuel, sexe
                order by total desc
                limit 10
                """;
        try (Connection connection = DriverManager.getConnection("jdbc:duckdb:");
             Statement statement = connection.createStatement();
             ResultSet rows = statement.executeQuery(sql)) {
            System.out.println(Table.read().db(rows, "top"));
        }
        Measure.report("DuckDB", start);
    }
}

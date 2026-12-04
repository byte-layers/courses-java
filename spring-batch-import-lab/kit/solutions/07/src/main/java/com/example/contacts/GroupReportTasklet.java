package com.example.contacts;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.batch.core.scope.context.ChunkContext;
import org.springframework.batch.core.step.StepContribution;
import org.springframework.batch.core.step.tasklet.Tasklet;
import org.springframework.batch.infrastructure.repeat.RepeatStatus;
import org.springframework.jdbc.core.JdbcTemplate;

public class GroupReportTasklet implements Tasklet {

    private static final Logger log = LoggerFactory.getLogger(GroupReportTasklet.class);

    private final JdbcTemplate jdbcTemplate;

    public GroupReportTasklet(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    @Override
    public RepeatStatus execute(StepContribution contribution, ChunkContext chunkContext) throws Exception {
        List<String> lines = new ArrayList<>();
        lines.add("groupe;contacts");
        lines.addAll(jdbcTemplate.query(
                "SELECT group_name, COUNT(*) AS total FROM contact GROUP BY group_name ORDER BY group_name",
                (row, rowNum) -> row.getString("group_name") + ";" + row.getLong("total")));
        Path report = Path.of("output/contacts-par-groupe.csv");
        Files.createDirectories(report.getParent());
        Files.write(report, lines);
        log.info("Rapport écrit dans {} : {}", report, lines);
        return RepeatStatus.FINISHED;
    }
}

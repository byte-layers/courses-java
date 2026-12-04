package com.example.contacts;

import javax.sql.DataSource;
import org.springframework.batch.core.configuration.annotation.StepScope;
import org.springframework.batch.core.job.Job;
import org.springframework.batch.core.job.builder.JobBuilder;
import org.springframework.batch.core.repository.JobRepository;
import org.springframework.batch.core.step.Step;
import org.springframework.batch.core.step.builder.StepBuilder;
import org.springframework.batch.infrastructure.item.database.JdbcBatchItemWriter;
import org.springframework.batch.infrastructure.item.database.builder.JdbcBatchItemWriterBuilder;
import org.springframework.batch.infrastructure.item.file.FlatFileItemReader;
import org.springframework.batch.infrastructure.item.file.FlatFileParseException;
import org.springframework.batch.infrastructure.item.file.builder.FlatFileItemReaderBuilder;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.core.io.FileSystemResource;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.transaction.PlatformTransactionManager;

@Configuration
public class ImportJobConfig {

    @Bean
    @StepScope
    public FlatFileItemReader<Contact> contactReader(
            @Value("#{jobParameters['input.file']}") String inputFile) {
        return new FlatFileItemReaderBuilder<Contact>()
                .name("contactReader")
                .resource(new FileSystemResource(inputFile))
                .linesToSkip(1)
                .delimited()
                .delimiter(";")
                .names("lastname", "firstname", "email", "phone", "city", "zipCode", "groupName")
                .targetType(Contact.class)
                .build();
    }

    @Bean
    public JdbcBatchItemWriter<Contact> contactWriter(DataSource dataSource) {
        return new JdbcBatchItemWriterBuilder<Contact>()
                .dataSource(dataSource)
                .sql("INSERT INTO contact (lastname, firstname, email, phone, city, zip_code, group_name)"
                        + " VALUES (:lastname, :firstname, :email, :phone, :city, :zipCode, :groupName)")
                .beanMapped()
                .build();
    }

    @Bean
    public Step importStep(JobRepository jobRepository, PlatformTransactionManager transactionManager,
            FlatFileItemReader<Contact> contactReader, JdbcBatchItemWriter<Contact> contactWriter) {
        return new StepBuilder("importStep", jobRepository)
                .<Contact, Contact>chunk(500)
                .transactionManager(transactionManager)
                .reader(contactReader)
                .processor(new ContactProcessor())
                .writer(contactWriter)
                .faultTolerant()
                .skip(FlatFileParseException.class)
                .skip(InvalidContactException.class)
                .skipLimit(10)
                .skipListener(new SkippedLineLogger())
                .build();
    }

    @Bean
    public Step reportStep(JobRepository jobRepository, PlatformTransactionManager transactionManager,
            JdbcTemplate jdbcTemplate) {
        return new StepBuilder("reportStep", jobRepository)
                .tasklet(new GroupReportTasklet(jdbcTemplate), transactionManager)
                .build();
    }

    @Bean
    public Job importContactsJob(JobRepository jobRepository, Step importStep, Step reportStep) {
        return new JobBuilder("importContactsJob", jobRepository)
                .start(importStep)
                .next(reportStep)
                .build();
    }
}

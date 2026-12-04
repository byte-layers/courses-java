package com.example.contacts;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.batch.core.configuration.annotation.StepScope;
import org.springframework.batch.core.job.Job;
import org.springframework.batch.core.job.builder.JobBuilder;
import org.springframework.batch.core.repository.JobRepository;
import org.springframework.batch.core.step.Step;
import org.springframework.batch.core.step.builder.StepBuilder;
import org.springframework.batch.infrastructure.item.ItemWriter;
import org.springframework.batch.infrastructure.item.file.FlatFileItemReader;
import org.springframework.batch.infrastructure.item.file.builder.FlatFileItemReaderBuilder;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.core.io.FileSystemResource;
import org.springframework.transaction.PlatformTransactionManager;

@Configuration
public class ImportJobConfig {

    private static final Logger log = LoggerFactory.getLogger(ImportJobConfig.class);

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
                .maxItemCount(2000)
                .build();
    }

    @Bean
    public ItemWriter<Contact> logWriter() {
        return chunk -> log.info("Chunk de {} contacts, le premier : {}",
                chunk.size(), chunk.getItems().getFirst());
    }

    @Bean
    public Step importStep(JobRepository jobRepository, PlatformTransactionManager transactionManager,
            FlatFileItemReader<Contact> contactReader, ItemWriter<Contact> logWriter) {
        return new StepBuilder("importStep", jobRepository)
                .<Contact, Contact>chunk(500)
                .transactionManager(transactionManager)
                .reader(contactReader)
                .processor(new ContactProcessor())
                .writer(logWriter)
                .build();
    }

    @Bean
    public Job importContactsJob(JobRepository jobRepository, Step importStep) {
        return new JobBuilder("importContactsJob", jobRepository)
                .start(importStep)
                .build();
    }
}

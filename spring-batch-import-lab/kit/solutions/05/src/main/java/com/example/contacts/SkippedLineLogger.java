package com.example.contacts;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.batch.core.listener.SkipListener;
import org.springframework.batch.infrastructure.item.file.FlatFileParseException;

public class SkippedLineLogger implements SkipListener<Contact, Contact> {

    private static final Logger log = LoggerFactory.getLogger(SkippedLineLogger.class);

    @Override
    public void onSkipInRead(Throwable error) {
        if (error instanceof FlatFileParseException e) {
            log.warn("Ligne {} ignorée à la lecture : {}", e.getLineNumber(), e.getInput());
        }
    }

    @Override
    public void onSkipInProcess(Contact contact, Throwable error) {
        log.warn("Contact ignoré ({}) : {}", error.getMessage(), contact);
    }
}

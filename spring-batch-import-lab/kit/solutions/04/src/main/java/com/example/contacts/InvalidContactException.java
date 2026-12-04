package com.example.contacts;

public class InvalidContactException extends RuntimeException {

    public InvalidContactException(String message) {
        super(message);
    }
}

package com.example.contacts;

public record Contact(String lastname, String firstname, String email, String phone,
        String city, String zipCode, String groupName) {
}

package com.example.contacts.web.dto;

import com.example.contacts.entity.ContactGroup;

public record GroupResponse(Long id, String name) {

    public static GroupResponse from(ContactGroup group) {
        return new GroupResponse(group.getId(), group.getName());
    }
}

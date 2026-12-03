package com.example.contacts.web.dto;

import com.example.contacts.entity.Contact;
import java.util.List;

public record ContactResponse(
        Long id,
        String lastname,
        String firstname,
        String email,
        String tel,
        String group,
        List<AddressDto> addresses) {

    public static ContactResponse from(Contact contact) {
        return new ContactResponse(
                contact.getId(),
                contact.getLastname(),
                contact.getFirstname(),
                contact.getEmail(),
                contact.getTel(),
                contact.getGroup() == null ? null : contact.getGroup().getName(),
                contact.getAddresses().stream().map(AddressDto::from).toList());
    }
}

package com.example.contacts.web.dto;

import com.example.contacts.entity.Contact;
import jakarta.validation.Valid;
import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;
import java.util.List;

public record ContactRequest(
        @NotBlank String lastname,
        @NotBlank String firstname,
        @Email String email,
        String tel,
        String group,
        List<@Valid AddressDto> addresses) {

    public Contact toEntity() {
        Contact contact = new Contact();
        contact.setLastname(lastname);
        contact.setFirstname(firstname);
        contact.setEmail(email);
        contact.setTel(tel);
        if (addresses != null) {
            addresses.forEach(a -> contact.addAddress(a.toEntity()));
        }
        return contact;
    }
}

package com.example.contacts;

import org.springframework.batch.infrastructure.item.ItemProcessor;

public class ContactProcessor implements ItemProcessor<Contact, Contact> {

    private static final String EMAIL = "[^@\\s]+@[^@\\s]+\\.[^@\\s]+";

    @Override
    public Contact process(Contact contact) {
        String lastname = contact.lastname().strip();
        String email = contact.email().strip().toLowerCase();
        if (lastname.isEmpty()) {
            throw new InvalidContactException("nom vide");
        }
        if (!email.matches(EMAIL)) {
            throw new InvalidContactException("adresse mail invalide : " + email);
        }
        String phone = contact.phone().replaceAll("[^0-9+]", "").replaceFirst("^\\+33", "0");
        return new Contact(lastname.toUpperCase(), contact.firstname().strip(), email,
                phone.isEmpty() ? null : phone, contact.city().strip(), contact.zipCode().strip(),
                contact.groupName().strip());
    }
}

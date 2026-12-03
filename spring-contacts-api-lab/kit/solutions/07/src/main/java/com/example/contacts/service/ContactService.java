package com.example.contacts.service;

import com.example.contacts.entity.Contact;
import com.example.contacts.repository.ContactGroupRepository;
import com.example.contacts.repository.ContactRepository;
import java.util.List;
import java.util.Optional;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@Transactional(readOnly = true)
public class ContactService {

    private final ContactRepository contacts;
    private final ContactGroupRepository groups;

    public ContactService(ContactRepository contacts, ContactGroupRepository groups) {
        this.contacts = contacts;
        this.groups = groups;
    }

    public List<Contact> findAll() {
        return contacts.findAll();
    }

    public Optional<Contact> findById(Long id) {
        return contacts.findById(id);
    }

    public List<Contact> search(String part) {
        return contacts.findByLastnameContainingIgnoreCase(part);
    }

    public List<Contact> findByEmailDomain(String domain) {
        return contacts.findByEmailDomain(domain);
    }

    @Transactional
    public Contact create(Contact contact, String groupName) {
        contact.setGroup(groupName == null ? null : groups.findByName(groupName).orElse(null));
        return contacts.save(contact);
    }

    @Transactional
    public Optional<Contact> update(Long id, Contact changes, String groupName) {
        return contacts.findById(id).map(contact -> {
            contact.setLastname(changes.getLastname());
            contact.setFirstname(changes.getFirstname());
            contact.setEmail(changes.getEmail());
            contact.setTel(changes.getTel());
            contact.setGroup(groupName == null ? null : groups.findByName(groupName).orElse(null));
            return contact;
        });
    }

    @Transactional
    public boolean delete(Long id) {
        if (!contacts.existsById(id)) {
            return false;
        }
        contacts.deleteById(id);
        return true;
    }
}

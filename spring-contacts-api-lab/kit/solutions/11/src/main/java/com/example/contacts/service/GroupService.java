package com.example.contacts.service;

import com.example.contacts.entity.Contact;
import com.example.contacts.entity.ContactGroup;
import com.example.contacts.repository.ContactGroupRepository;
import com.example.contacts.repository.ContactRepository;
import java.util.List;
import java.util.Optional;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@Transactional(readOnly = true)
public class GroupService {

    private final ContactGroupRepository groups;
    private final ContactRepository contacts;

    public GroupService(ContactGroupRepository groups, ContactRepository contacts) {
        this.groups = groups;
        this.contacts = contacts;
    }

    public List<ContactGroup> findAll() {
        return groups.findAll();
    }

    public Optional<List<Contact>> findContacts(String name) {
        return groups.findByName(name).map(group -> contacts.findByGroupName(group.getName()));
    }
}

package com.example.contacts.repository;

import com.example.contacts.entity.ContactGroup;
import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;

public interface ContactGroupRepository extends JpaRepository<ContactGroup, Long> {

    Optional<ContactGroup> findByName(String name);
}

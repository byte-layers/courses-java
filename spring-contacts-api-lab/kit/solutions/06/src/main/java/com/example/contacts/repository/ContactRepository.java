package com.example.contacts.repository;

import com.example.contacts.entity.Contact;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;

public interface ContactRepository extends JpaRepository<Contact, Long> {

    List<Contact> findByLastnameContainingIgnoreCase(String part);

    @Query("SELECT c FROM Contact c WHERE c.group.name = :name ORDER BY c.lastname")
    List<Contact> findByGroupName(String name);

    @Query(value = "SELECT * FROM contact WHERE email LIKE CONCAT('%@', :domain)", nativeQuery = true)
    List<Contact> findByEmailDomain(String domain);
}

package com.example.contacts.web;

import com.example.contacts.entity.Contact;
import com.example.contacts.service.ContactService;
import java.util.List;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/v1/contacts")
public class ContactController {

    private final ContactService service;

    public ContactController(ContactService service) {
        this.service = service;
    }

    @GetMapping
    public List<Contact> list(@RequestParam(required = false) String q,
                              @RequestParam(required = false) String domain) {
        if (q != null) {
            return service.search(q);
        }
        if (domain != null) {
            return service.findByEmailDomain(domain);
        }
        return service.findAll();
    }

    @GetMapping("/{id}")
    public ResponseEntity<Contact> get(@PathVariable Long id) {
        return ResponseEntity.of(service.findById(id));
    }
}

package com.example.contacts.web;

import com.example.contacts.entity.Contact;
import com.example.contacts.service.ContactService;
import com.example.contacts.web.dto.ContactResponse;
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
    public List<ContactResponse> list(@RequestParam(required = false) String q,
                                      @RequestParam(required = false) String domain) {
        List<Contact> found;
        if (q != null) {
            found = service.search(q);
        } else if (domain != null) {
            found = service.findByEmailDomain(domain);
        } else {
            found = service.findAll();
        }
        return found.stream().map(ContactResponse::from).toList();
    }

    @GetMapping("/{id}")
    public ResponseEntity<ContactResponse> get(@PathVariable Long id) {
        return ResponseEntity.of(service.findById(id).map(ContactResponse::from));
    }
}

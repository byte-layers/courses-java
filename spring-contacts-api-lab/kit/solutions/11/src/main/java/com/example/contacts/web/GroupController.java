package com.example.contacts.web;

import com.example.contacts.service.GroupService;
import com.example.contacts.web.dto.ContactResponse;
import com.example.contacts.web.dto.GroupResponse;
import java.util.List;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/v1/groups")
public class GroupController {

    private final GroupService service;

    public GroupController(GroupService service) {
        this.service = service;
    }

    @GetMapping
    public List<GroupResponse> list() {
        return service.findAll().stream().map(GroupResponse::from).toList();
    }

    @GetMapping("/{name}/contacts")
    public ResponseEntity<List<ContactResponse>> contacts(@PathVariable String name) {
        return ResponseEntity.of(service.findContacts(name)
                .map(found -> found.stream().map(ContactResponse::from).toList()));
    }
}

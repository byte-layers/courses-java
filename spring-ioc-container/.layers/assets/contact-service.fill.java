// ContactService.java : un bean que Spring trouve tout seul et à qui il passe le repository
package fr.example.contacts;

import org.springframework.stereotype.*;
import java.util.List;

@_____
public class ContactService {
    private final _____ repo;

    public ContactService(_____ repo) {
        this.repo = repo;
    }

    public List<String> listAll() { return repo.findAll(); }
}

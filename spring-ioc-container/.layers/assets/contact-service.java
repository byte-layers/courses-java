// ContactService.java : un bean que Spring trouve tout seul et à qui il passe le repository
package fr.example.contacts;

import org.springframework.stereotype.*;
import java.util.List;

@Service
public class ContactService {
    private final ContactRepository repo;

    public ContactService(ContactRepository repo) {
        this.repo = repo;
    }

    public List<String> listAll() { return repo.findAll(); }
}

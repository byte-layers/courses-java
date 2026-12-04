package com.example.namesapi;

import java.util.List;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class NamesController {

    private final NamesService service;

    public NamesController(NamesService service) {
        this.service = service;
    }

    @GetMapping("/names/{name}/decades")
    public List<DecadeCount> decades(@PathVariable String name) {
        return service.decades(name);
    }

    @GetMapping("/years/{year}/top")
    public List<NameCount> top(@PathVariable int year) {
        return service.top(year);
    }
}

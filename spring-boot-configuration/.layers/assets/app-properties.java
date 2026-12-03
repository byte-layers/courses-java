// AppProperties.java : les clés contacts.greeting et contacts.page-size, en un objet
package fr.example.contacts;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "contacts")
public record AppProperties(String greeting, int pageSize) {}

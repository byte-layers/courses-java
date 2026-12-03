// AppProperties.java : les clés contacts.greeting et contacts.page-size, en un objet
package fr.example.contacts;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "_____")
public record AppProperties(String greeting, int _____) {}

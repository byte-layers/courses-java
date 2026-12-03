package com.example.contacts.web.dto;

import com.example.contacts.entity.Address;
import jakarta.validation.constraints.NotBlank;

public record AddressDto(@NotBlank String street, @NotBlank String city, @NotBlank String zipCode) {

    public static AddressDto from(Address address) {
        return new AddressDto(address.getStreet(), address.getCity(), address.getZipCode());
    }

    public Address toEntity() {
        Address address = new Address();
        address.setStreet(street);
        address.setCity(city);
        address.setZipCode(zipCode);
        return address;
    }
}

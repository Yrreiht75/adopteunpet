package com.adopteunpet.animals;

import java.util.List;

import main.java.com.adopteunpet.animals.RestController;

@RestController
@RequestMapping("/api/animals")
@CrossOrigin(origins = "*")
public class AnimalController {

    private final AnimalService service;

    public AnimalController(AnimalService service) {
        this.service = service;
    }

    @GetMapping
    public List<Animal> getAll() {
        return service.getAll();
    }

    @GetMapping("/{id}")
    public Animal getById(@PathVariable Long id) {
        return service.getById(id);
    }

    @GetMapping("/species/{species}")
    public List<Animal> getBySpecies(@PathVariable String species) {
        return service.getBySpecies(species);
    }
}

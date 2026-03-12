package com.adopteunpet.animals;

import org.springframework.stereotype.Service;

import java.util.List;

@Service
public class AnimalService {

    private final AnimalRepository repo;

    public AnimalService(AnimalRepository repo) {
        this.repo = repo;
    }

    public List<Animal> getAll() {
        return repo.findAll();
    }

    public Animal getById(Long id) {
        return repo.findById(id)
                .orElseThrow(() -> new RuntimeException("Animal not found: " + id));
    }

    public List<Animal> getBySpecies(String species) {
        return repo.findBySpeciesIgnoreCase(species);
    }
}
